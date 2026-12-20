# Methodische Grundlagen für den Fragebogen „Verhalten bei einem großflächigen Stromausfall“

**Stand:** 17.12.2026 · Begleitdokument zu [`fragebogen.md`](fragebogen.md) und [`methodik_review.md`](methodik_review.md)

## Wozu dieses Dokument da ist

Hier steht, was Testtheorie und Survey-Methodik zu den Entscheidungen sagen, die in unserem Fragebogen getroffen werden. Jedes Kapitel endet mit **Prüffragen**. Mit diesen Prüffragen wurde der Fragebogen in `methodik_review.md` Frage für Frage durchgegangen.

**Zu den Quellen.** Jede Quelle unten wurde am 17.12.2026 über ihren DOI oder ihre URL aufgelöst (Crossref, doi.org, Verlagsseite). Damit ist geprüft, dass es die Quelle gibt und dass Autoren, Jahr, Titel und Zeitschrift stimmen. **Nicht** geprüft ist, ob jede inhaltliche Aussage, die ich einer Quelle zuschreibe, dort genau so steht: Die meisten Volltexte habe ich nicht gelesen. Aussagen, die ich aus dem allgemeinen Fachkonsens kenne, aber keiner Quelle sicher zuordnen kann, sind mit **„zu prüfen“** markiert. Bevor du eine Quelle in einer Bewerbung oder Veröffentlichung zitierst, lies wenigstens das Abstract.

**Ehrlichkeitshinweis:** Alle Daten des Projekts sind simuliert. Dieses Dokument bewertet den *Entwurf* eines Fragebogens; es gibt noch keine echten Antworten.

---

## Inhalt

1. [Der Antwortprozess: Was beim Beantworten einer Frage passiert](#1-der-antwortprozess)
2. [Total Survey Error: Wo Fehler entstehen](#2-total-survey-error)
3. [Klassische Testtheorie und Reliabilität](#3-klassische-testtheorie-und-reliabilität)
4. [Validität](#4-validität)
5. [Skalenkonstruktion und Itemformulierung](#5-skalenkonstruktion-und-itemformulierung)
6. [Antwortformate: Likert, Mittelkategorie, „weiß nicht“](#6-antwortformate)
7. [Antworttendenzen und Satisficing](#7-antworttendenzen-und-satisficing)
8. [Fragereihenfolge und Kontexteffekte](#8-fragereihenfolge-und-kontexteffekte)
9. [Faktorielle Surveys und Vignetten](#9-faktorielle-surveys-und-vignetten)
10. [Hypothetisches Verhalten: Absicht ist nicht Handlung](#10-hypothetisches-verhalten)
11. [PMT und verwandte Modelle: Was gemessen werden muss](#11-pmt-und-verwandte-modelle)
12. [Datenqualität online: Aufmerksamkeit, Speeder, Ernsthaftigkeit](#12-datenqualität-online)
13. [Web- und Smartphone-Design](#13-web--und-smartphone-design)
14. [Stichprobe, Panels, Gewichtung](#14-stichprobe-panels-gewichtung)
15. [Pretest: Kognitive Interviews und Web Probing](#15-pretest)
16. [Datenschutz und Forschungsethik](#16-datenschutz-und-forschungsethik)
17. [Literatur](#17-literatur)

---

## 1. Der Antwortprozess

Das einflussreichste Modell dazu, wie Menschen Fragen beantworten, stammt von Tourangeau, Rips und Rasinski (2000). Es zerlegt die Antwort in vier Schritte:

1. **Verstehen:** Was meint die Frage? Welche Begriffe, welcher Zeitraum, wer ist gemeint?
2. **Abrufen:** Welche Informationen hole ich aus dem Gedächtnis?
3. **Urteilen:** Wie verrechne ich das zu einer Einschätzung?
4. **Antworten:** Wie bilde ich mein Urteil auf die vorgegebenen Kategorien ab (und passe es eventuell an, z. B. sozial erwünscht)?

Jeder Schritt kann scheitern. Schwarz (1999) zeigt, dass Befragte *alles* am Fragebogen als Information nutzen: die Antwortkategorien, die Zahlen auf einer Skala, die vorherige Frage. Ein bekanntes Beispiel: Eine Skala von −5 bis +5 wird anders verstanden als eine von 0 bis 10, obwohl die Beschriftung der Enden gleich ist (Schwarz et al., 1991).

Für hypothetische Szenarien ist Schritt 2 besonders heikel. Wer nie einen mehrtägigen Stromausfall erlebt hat, kann nichts abrufen, sondern muss **simulieren**. Die Antwort entsteht dann zum Teil erst beim Fragen, und sie hängt stark davon ab, was die Frage nahelegt.

**Prüffragen:** Versteht jede Person jeden Begriff gleich (z. B. „Anlaufstelle“, „Gebiet verlassen“)? Ist der Zeitraum klar? Gibt es etwas, das abgerufen werden *kann*, oder muss die Person raten? Legen Antwortkategorien eine „normale“ Antwort nahe?

---

## 2. Total Survey Error

Das Konzept **Total Survey Error** (Groves & Lyberg, 2010) ordnet alle Fehler einer Befragung zwei Seiten zu:

| Seite | Fehlerquelle | Beispiel bei uns |
|---|---|---|
| **Repräsentation** | Abdeckung (Coverage) | Menschen ohne Internet fehlen, gerade Ältere, die bei Stromausfall besonders verletzlich sind |
| | Stichprobe (Sampling) | Online-Access-Panel ist keine Zufallsstichprobe |
| | Nonresponse | Wer sich für Krisenvorsorge interessiert, nimmt eher teil |
| | Anpassung (Gewichtung) | Gewichtung nach Alter/Geschlecht/Bildung korrigiert nur, was mit diesen Merkmalen zusammenhängt |
| **Messung** | Validität | Misst SW01 wirklich wahrgenommenen Schweregrad? |
| | Messfehler | Satisficing, Antworttendenzen, Missverständnisse |
| | Verarbeitung | Umkodierung SoSci-Wert → Codebook-Code |

Der Nutzen dieses Rahmens: Man sieht, dass eine perfekte Skala nichts nützt, wenn die Stichprobe die verletzlichen Gruppen nicht enthält, und umgekehrt.

**Prüffragen:** Für welche Teilgruppen (Ältere, Pflegebedürftige, Menschen mit Geräten, Hochhausbewohner) sollen Aussagen gemacht werden? Sind sie in der Stichprobe ausreichend vertreten? Welche Fehler kann das Design selbst nicht beheben?

---

## 3. Klassische Testtheorie und Reliabilität

### Grundidee

Die klassische Testtheorie (KTT) nimmt an, dass jeder beobachtete Wert aus einem **wahren Wert** und einem **zufälligen Messfehler** besteht: X = T + E. **Reliabilität** ist der Anteil der beobachteten Varianz, der auf wahre Unterschiede zwischen Personen zurückgeht: Var(T) / Var(X). Eine Einführung auf Deutsch gibt Moosbrugger und Kelava (2020).

### Cronbachs Alpha und seine Grenzen

Cronbachs Alpha (Cronbach, 1951) schätzt die Reliabilität aus den Korrelationen der Items untereinander. Es ist aber nur unter strengen Annahmen eine gute Schätzung:

- **Tau-Äquivalenz:** Alle Items müssen gleich stark auf dem Konstrukt laden. Ist das verletzt, unterschätzt Alpha die Reliabilität.
- **Eindimensionalität:** Ein hohes Alpha beweist *nicht*, dass die Skala nur eine Sache misst. Alpha steigt auch mit der Itemzahl und kann bei zwei korrelierten Dimensionen hoch sein.
- **Unkorrelierte Fehler:** Ähnlich formulierte Items (gleiches Wort, gleiche Satzstruktur) teilen Fehler und blähen Alpha auf.

Sijtsma (2009) und McNeish (2018) argumentieren deshalb, Alpha durch modellbasierte Koeffizienten zu ersetzen, vor allem **McDonalds Omega**. Dunn, Baguley und Brunsden (2014) geben eine praktische Anleitung mit R.

**Für Marvin vertraut:** Das ist dieselbe Logik wie bei Mixed Models. Omega kommt aus einem Faktormodell, so wie die Intraklassenkorrelation aus einem Random-Intercept-Modell. In R: `psych::omega()` oder `semTools::compRelSEM()` auf einem `lavaan`-Modell.

### Drei Items pro Skala

Mit drei Items ist ein Ein-Faktor-Modell gerade identifiziert (null Freiheitsgrade). Man kann also die Struktur einer einzelnen Skala nicht testen, nur in einem gemeinsamen Modell mit mehreren Faktoren. Kurze Skalen sind in Bevölkerungsbefragungen üblich und vertretbar. Sie sind aber anfälliger dafür, dass ein einziges schlechtes Item die Skala dominiert. Bergkvist und Rossiter (2007) zeigen, dass für eindeutige, konkrete Konstrukte sogar Einzelitems genauso gut vorhersagen können. Das ist ein Argument für kurze, aber sehr sauber formulierte Skalen.

### Ordinale Daten in der Faktorenanalyse

Likert-Items mit 5 Stufen sind ordinal. Rhemtulla, Brosseau-Liard und Savalei (2012) haben verglichen, wann man sie als stetig behandeln darf. Grob: ab etwa 5 Kategorien und ohne starke Schiefe sind robuste ML-Schätzer brauchbar; bei weniger Kategorien oder schiefen Verteilungen ist ein kategorialer Schätzer (WLSMV, polychorische Korrelationen) besser. Für Fit-Indizes werden oft die Grenzwerte von Hu und Bentler (1999) genutzt; Marsh, Hau und Wen (2004) warnen davor, sie als starre Regeln zu verwenden.

### Messinvarianz

Wenn Gruppen verglichen werden (z. B. Alt vs. Jung, mit vs. ohne Kinder), muss die Skala in beiden Gruppen dasselbe messen. Das prüft man stufenweise (konfigural → metrisch → skalar) mit Mehrgruppen-CFA (Putnick & Bornstein, 2016; Steinmetz et al., 2009). Für das ABM ist das wichtig, weil Agenten-Eigenschaften nach Bevölkerungsgruppen verteilt werden.

**Prüffragen:** Ist jede Skala eindimensional geplant? Sind die drei Items inhaltlich verschieden genug, um nicht nur Wortwiederholungen zu sein, aber ähnlich genug, um dasselbe Konstrukt zu messen? Wird Omega statt (nur) Alpha berichtet? Wird Messinvarianz für die relevanten Gruppen geprüft?

---

## 4. Validität

### Validität ist eine Eigenschaft von Schlüssen, nicht von Tests

Messick (1995) hat Validität als einheitliches Konzept beschrieben: Es geht darum, ob die *Interpretation* der Testwerte durch Belege gestützt ist. Diese Sicht übernehmen auch die *Standards for Educational and Psychological Testing* (AERA, APA & NCME, 2014). Die klassische Idee der Konstruktvalidität geht auf Cronbach und Meehl (1955) zurück: Ein Konstrukt ist in ein Netz theoretischer Beziehungen eingebettet („nomologisches Netz“), und die Messung muss sich in dieses Netz fügen.

### Arten von Validitätsbelegen (nach den Standards)

| Belegart | Frage | Bei uns |
|---|---|---|
| Testinhalt | Decken die Items das Konstrukt ab, und nur das? | Expertenurteil, Abgleich mit PMT-Definitionen |
| Antwortprozess | Denken Befragte beim Antworten an das Gemeinte? | Kognitive Interviews |
| Interne Struktur | Passt die Faktorstruktur? | CFA mit 5 Faktoren |
| Beziehungen zu anderen Variablen | Korreliert es wie erwartet? | Schwere ↔ Medikamentenbedarf, Vorrat ↔ Selbstwirksamkeit, Vignetten ↔ Spielverhalten |
| Konsequenzen | Was folgt aus der Nutzung? | Fehlentscheidungen in der Planung, wenn das ABM falsche Parameter bekommt |

### Aktuelle Kritik: „Questionable Measurement Practices“

Flake, Pek und Hehman (2017) zeigen, dass in sozial- und persönlichkeitspsychologischen Studien Skalen oft ohne Validitätsbelege eingesetzt werden. Flake und Fried (2020) nennen das *questionable measurement practices*: selbst gebaute Skalen ohne Begründung, nachträglich gekürzte oder umformulierte Items, nur Alpha als „Validierung“. Ihre Empfehlung: Messentscheidungen offenlegen und begründen. Für die Entwicklung neuer Skalen geben Clark und Watson (2019) und Boateng et al. (2018) ausführliche Leitfäden.

**Prüffragen:** Ist für jedes Konstrukt definiert, was es ist und was es *nicht* ist? Welche Belege für Validität sind geplant (nicht nur Alpha)? Gibt es Kriterien, gegen die man validieren kann (Spielverhalten, Vorsorgeverhalten)?

---

## 5. Skalenkonstruktion und Itemformulierung

### Regeln für gute Items

Die deutschsprachigen Standardquellen sind Porst (2014) und die GESIS Survey Guidelines zur Frageformulierung (Lenzner & Menold, 2015). Die wichtigsten Regeln:

1. **Ein Item, ein Inhalt.** Keine *double-barreled* Items („Essen, Wasser oder Medikamente“, „versorgen oder Hilfe bekommen“). Wer bei einem Teil zustimmt und beim anderen nicht, weiß nicht, was er ankreuzen soll, und der Forscher weiß nicht, worauf sich die Antwort bezog.
2. **Einfache, eindeutige Begriffe.** Keine Fachwörter, keine vagen Mengenangaben („länger“, „schnell“) ohne Bezug.
3. **Keine doppelten Verneinungen.** Besonders bei Zustimmungsskalen: „stimme nicht zu“ zu einem verneinten Satz ist schwer.
4. **Kurze Sätze.** Lenzner, Kaczmirek und Lenzner (2010) zeigen in einem Experiment, dass sprachlich schwierige Formulierungen (z. B. lange Nominalphrasen, vage Begriffe, niedrigfrequente Wörter) die Antwortzeit messbar verlängern, ein Hinweis auf höhere kognitive Last.
5. **Gleicher Bezugspunkt.** Alle Items einer Skala sollten dieselbe Bezugseinheit haben (ich vs. mein Haushalt vs. meine Region).
6. **Konstruktnähe.** Jedes Item sollte das Konstrukt treffen und nicht ein Nachbarkonstrukt (z. B. Furcht statt Schweregrad, Verhaltensabsicht statt Handlungskosten).

### Positiv und negativ gepolte Items

Traditionell empfiehlt man, einige Items umgekehrt zu polen, um Zustimmungstendenz (Akquieszenz) auszugleichen. Weijters und Baumgartner (2012) fassen zusammen, dass umgepolte und verneinte Items eigene Fehler erzeugen (Missverständnis, Unaufmerksamkeit) und oft einen künstlichen „Methodenfaktor“ bilden. Die Empfehlung in der Literatur ist heute differenziert: umgepolte Items *ohne* Verneinung (also inhaltlich gegensätzliche Aussagen) können helfen; verneinte Items („nicht“) eher vermeiden.

**Prüffragen:** Enthält ein Item mehr als einen Inhalt? Ist der Bezugspunkt einheitlich? Trifft jedes Item genau sein Konstrukt? Sind alle Items in dieselbe Richtung gepolt, und ist dann Akquieszenz kontrollierbar?

---

## 6. Antwortformate

### Zustimmungs- vs. itemspezifische Skalen

Bei Zustimmungsskalen („stimme zu – stimme nicht zu“) muss die Person ihr Urteil erst in Zustimmung übersetzen. Saris, Revilla, Krosnick und Shaeffer (2010) haben in Multi-Trait-Multi-Method-Experimenten gezeigt, dass **itemspezifische Formate** (die Antwortkategorien benennen direkt die Dimension, z. B. „überhaupt nicht schwerwiegend … äußerst schwerwiegend“) im Mittel eine höhere Messqualität haben als Zustimmungsformate. Zustimmungsformate sind außerdem anfälliger für Akquieszenz.

### Anzahl der Stufen

Revilla, Saris und Krosnick (2014) fanden für Zustimmungsskalen, dass 5 Kategorien eine bessere Messqualität hatten als 7 oder 11. Für itemspezifische Skalen können mehr Stufen sinnvoll sein. Die GESIS-Guideline von Menold und Bogner (2014) fasst die Befunde zu Stufenzahl, Beschriftung und Mittelkategorie auf Deutsch zusammen: alle Stufen verbal beschriften erhöht die Reliabilität; Mittelkategorie ist sinnvoll, wenn ein neutraler Standpunkt inhaltlich möglich ist.

### „Weiß nicht“ und „keine Angabe“

Krosnick et al. (2002) zeigen in mehreren Experimenten, dass eine explizite „keine Meinung“-Option die Datenqualität **nicht** verbessert. Sie zieht auch Personen an, die eine Meinung hätten, aber den Aufwand scheuen (Satisficing). Bei Wissens- oder Faktenfragen („Wie viele Tage …?“) ist „weiß nicht“ dagegen eine echte Antwort und sinnvoll. Bei sensiblen Fragen (Gesundheit) ist „keine Angabe“ aus ethischen Gründen geboten.

### Numerische Schätzungen und Wahrscheinlichkeiten

Für Erwartungen über künftiges Verhalten empfiehlt Manski (2004), statt Ja/Nein **Wahrscheinlichkeiten** (0–100 %) abzufragen. Sie enthalten mehr Information und erlauben, Unsicherheit abzubilden. Das ist besonders interessant, weil das ABM selbst mit Wahrscheinlichkeiten arbeitet.

**Prüffragen:** Ist das Format itemspezifisch möglich? Passt die Stufenzahl? Ist „weiß nicht“ dort angeboten, wo Unwissen eine legitime Antwort ist, und dort weggelassen, wo es nur eine Ausweichoption wäre? Würde eine Wahrscheinlichkeitsabfrage besser zum Modell passen?

---

## 7. Antworttendenzen und Satisficing

### Satisficing

Krosnick (1991) beschreibt, dass Befragte den Aufwand des Antwortprozesses (Kapitel 1) oft abkürzen: Sie wählen die erste plausible Option, stimmen zu, nehmen die Mitte oder kreuzen überall dasselbe an (*straightlining*). Satisficing ist wahrscheinlicher, wenn die Aufgabe schwer, die Motivation gering und die Fähigkeit niedrig ist.

### Reihenfolgeeffekte bei Antwortoptionen

Krosnick und Alwin (1987) zeigen: Bei **visuell** präsentierten Antwortlisten werden die **ersten** Optionen häufiger gewählt (Primacy-Effekt), weil sie gründlicher verarbeitet werden. Das betrifft lange Listen mit nominalen Optionen besonders.

### Antwortstile

Antwortstile sind systematische Tendenzen unabhängig vom Inhalt: Zustimmung (Akquieszenz), Extremantworten, Mittelantworten. Baumgartner und Steenkamp (2001) zeigen, dass sie Mittelwerte *und* Korrelationen verzerren können. Übersichten geben Van Vaerenbergh und Thomas (2013) und auf Deutsch Bogner und Landrock (2015).

### Soziale Erwünschtheit

Krumpal (2013) fasst die Bedingungen zusammen: Sie ist stärker bei sensiblen Themen und in Interviews mit Interviewer, schwächer in selbst ausgefüllten Online-Befragungen. Bei uns könnte „Ich bleibe zu Hause“ als die vernünftige, solidarische Antwort erscheinen, und „Ich fahre tanken“ oder „Ich verlasse das Gebiet“ als egoistisch. Das ist eine Hypothese (**zu prüfen** im Pretest), aber plausibel.

### Common Method Bias

Wenn Prädiktor (PMT-Skala) und Kriterium (Vignettenantwort) im selben Fragebogen mit derselben Methode erhoben werden, können gemeinsame Methodeneinflüsse Zusammenhänge aufblähen. Podsakoff et al. (2003) beschreiben Ursachen und Gegenmaßnahmen (z. B. verschiedene Antwortformate, zeitliche oder optische Trennung, unterschiedliche Datenquellen). Das Serious Game ist bei uns genau so eine zweite Datenquelle.

**Prüffragen:** Wo ist die Aufgabe schwer genug, dass Satisficing wahrscheinlich wird? Gibt es lange nominale Listen mit fester Reihenfolge? Gibt es Antworten, die sozial erwünscht erscheinen? Teilen Prädiktor und Kriterium dieselbe Methode?

---

## 8. Fragereihenfolge und Kontexteffekte

Tourangeau und Rasinski (1988) beschreiben, wie frühere Fragen spätere beeinflussen: Sie aktivieren Gedanken (Priming), setzen einen Vergleichsmaßstab oder erzeugen Konsistenzdruck. Klassische Experimente dazu stammen von Schuman und Presser (1981). Für unseren Fragebogen heißt das:

- Wer **vor** den Vignetten 15 Aussagen über die Bedrohung durch Stromausfall bewertet hat, geht vermutlich mit erhöhter Bedrohungswahrnehmung in die Vignetten.
- Wer **nach** den Vignetten PMT-Items beantwortet, wird von den Vignetten beeinflusst (die Messung des Prädiktors ist dann nicht mehr unabhängig von der Behandlung).
- Bei mehreren Vignetten pro Person beeinflusst die erste die späteren (Carry-over). Deshalb randomisiert man ihre Reihenfolge und hält die Position (Slot) als Variable fest.

Es gibt keine perfekte Reihenfolge. Die übliche Lösung: Prädiktoren, die als stabile Personenmerkmale gedacht sind, **vor** der experimentellen Manipulation messen (damit sie nicht von ihr beeinflusst werden; siehe auch Montgomery, Nyhan & Torres, 2018, zu Post-Treatment-Variablen) und den Priming-Effekt in Kauf nehmen oder im Pretest mit einer geteilten Stichprobe (*split ballot*) prüfen.

**Prüffragen:** Was kommt vor der Manipulation, was danach? Werden Post-Treatment-Variablen als Kontrollvariablen oder Ausschlusskriterien verwendet? Wird die Position jeder Vignette gespeichert und ausgewertet?

---

## 9. Faktorielle Surveys und Vignetten

### Grundidee

Ein faktorieller Survey (Vignettenexperiment) legt Befragten kurze Situationsbeschreibungen vor, in denen einzelne Merkmale (Dimensionen) systematisch variiert werden. Weil die Merkmale zufällig zugewiesen werden, kann man ihren kausalen Effekt auf das Urteil schätzen. Das Standardlehrbuch ist Auspurg und Hinz (2015); methodische Überblicke geben Atzmüller und Steiner (2010), Wallander (2009) und für die Psychologie/Organisationsforschung Aguinis und Bradley (2014).

### Wichtige Designentscheidungen

| Entscheidung | Was die Literatur sagt |
|---|---|
| **Anzahl Dimensionen** | Wenige Dimensionen machen die Manipulation leicht durchschaubar (Gefahr: Befragte erraten, worum es geht, und antworten entsprechend). Zu viele überfordern. Auspurg und Hinz (2015) diskutieren diesen Zielkonflikt; als grobe Orientierung werden oft 5–8 Dimensionen genannt (**zu prüfen**, genaue Zahl im Buch nachlesen). |
| **Vignetten pro Person** | Mehr Vignetten erhöhen die Präzision innerhalb der Person, aber auch Ermüdung und Lerneffekte. Sauer et al. (2011) untersuchten in einer Bevölkerungsstichprobe, wie Alter und Bildung Antwortzeiten und Antwortkonsistenz in faktoriellen Surveys beeinflussen. |
| **Auswahl der Vignetten** | Bei kleinem Vignettenuniversum kann man alle Kombinationen nutzen (*full factorial*). Bei großem braucht man ein fraktioniertes Design oder geblockte Stichproben (Dülmer, 2007). |
| **Plausibilität** | Unrealistische Merkmalskombinationen erhöhen Abbrüche und Antwortinkonsistenz. Man sollte sie ausschließen oder im Pretest prüfen. |
| **Reihenfolge** | Reihenfolge randomisieren, Position speichern, Positionseffekte prüfen. |
| **Analyse** | Antworten sind in Personen genestet. Mehrebenenmodelle (Random Intercept pro Person) sind Standard (Auspurg & Hinz, 2015). Wiederholte Antworten innerhalb einer Vignette (bei uns die 5 Zeitpunkte) bilden eine weitere Ebene. |

### Externe Validität

Hainmueller, Hangartner und Yamamoto (2015) haben Vignetten- und Conjoint-Experimente mit echtem Verhalten (Einbürgerungsentscheidungen in Schweizer Gemeinden) verglichen. Die Effekte einzelner Merkmale wurden gut wiedergefunden, besonders im Conjoint-Format; die absoluten Niveaus aber weniger. Das ist für uns ein wichtiger Befund: Vignetten taugen eher für **relative Effekte** (Wie stark verändert eine Warnung die Neigung?) als für **absolute Raten** (Wie viel Prozent gehen in Stunde 3 los?). Horiuchi, Markovich und Yamamoto (2022) fanden, dass Conjoint-Designs mit vielen Merkmalen soziale Erwünschtheit verringern können.

### Analyse von zeitbezogenen Entscheidungen

Wenn man fragt „Würden Sie bis Zeitpunkt t losgehen, wenn Sie bis dahin noch nicht losgegangen sind?“, misst man eine **diskrete Hazardrate**. Das passt zum Ansatz der *discrete-time survival analysis* (Singer & Willett, 1993): Für jeden Zeitpunkt wird die bedingte Wahrscheinlichkeit des Ereignisses modelliert, und Personen, die das Ereignis schon hatten, fallen aus dem Risiko-Set. Wichtig ist dabei, dass die Zeitintervalle klar definiert sind.

**Prüffragen:** Sind die Dimensionen theoretisch begründet? Sind alle Kombinationen plausibel, auch über alle Zeitpunkte hinweg? Ist die Manipulation zu durchschaubar? Ist das Zeitintervall der abgefragten Entscheidung klar? Werden absolute Niveaus aus Vignetten interpretiert, obwohl sie dafür wenig taugen?

---

## 10. Hypothetisches Verhalten

### Intention-Behavior Gap

Sheeran (2002) hat in einer Meta-Analyse gezeigt, dass Absichten im Mittel nur einen Teil der Varianz im späteren Verhalten erklären (eine Meta-Analyse von Meta-Analysen; der Mittelwert der Korrelation wird oft mit etwa r = .53 angegeben, **zu prüfen**). Sheeran und Webb (2016) beschreiben, warum: Menschen fangen nicht an, vergessen, lassen sich ablenken oder geben auf.

### Evakuierungsforschung als nächste Analogie

Die beste empirische Analogie zu unserer Frage („Wer geht wann los?“) ist die Forschung zu Hurrikan-Evakuierungen. Kang, Lindell und Prater (2007) haben Erwartungen vor einem Sturm mit dem tatsächlichen Verhalten bei Hurrikan Lili verglichen: Erwartungen und Verhalten hingen zusammen, stimmten aber nicht überein. Huang, Lindell und Prater (2016) fassen in einer Meta-Analyse zusammen, welche Faktoren Evakuierung tatsächlich vorhersagen; offizielle Warnungen und Umweltsignale gehören zu den stärksten. (Genaue Effektgrößen **zu prüfen**.)

### Selbstbeobachtung hat Grenzen

Nisbett und Wilson (1977) zeigen, dass Menschen oft keinen Zugang zu den Gründen ihres Verhaltens haben und stattdessen plausible Theorien berichten. Fragen wie „Wie lange würden Sie im Kopf behalten, dass …?“ fragen genau nach so einem inneren Prozess. Jahedi und Méndez (2014) diskutieren aus ökonomischer Sicht, wann subjektive Angaben brauchbar sind.

### Folgerung für das Projekt

Das Projekt kombiniert schon die richtige Antwort auf dieses Problem: **Survey (Absicht) + Serious Game (Verhalten unter Druck)**, verknüpft über einen Random Intercept. Der Koeffizient `game_verschiebung` ist im Kern eine Schätzung der Intention-Behavior-Lücke. Es lohnt sich, das in der Doku genau so zu benennen.

**Prüffragen:** Welche Antworten sind Selbstprognosen über ungewohnte Situationen? Werden sie als Absicht interpretiert oder als Verhalten? Gibt es eine Validierung gegen Verhalten (Spiel, reale Ereignisse)?

---

## 11. PMT und verwandte Modelle

### Protection Motivation Theory

Rogers (1975) hat die PMT ursprünglich für Furchtappelle entwickelt; Maddux und Rogers (1983) haben Selbstwirksamkeit ergänzt. Die Theorie unterscheidet zwei Bewertungsprozesse:

| Prozess | Konstrukt | Definition (sinngemäß) |
|---|---|---|
| **Bedrohungsbewertung** | Schweregrad (*severity*) | Wie schlimm wären die Folgen, wenn die Bedrohung eintritt? |
| | Vulnerabilität (*vulnerability*) | Wie wahrscheinlich ist es, dass sie *mich* trifft? |
| | Belohnungen des Risikoverhaltens (*rewards*) | Was gewinne ich, wenn ich nichts tue / das Risikoverhalten beibehalte? |
| **Bewältigungsbewertung** | Handlungswirksamkeit (*response efficacy*) | Schützt die empfohlene Handlung wirksam? |
| | Selbstwirksamkeit (*self-efficacy*) | Traue ich mir zu, die Handlung auszuführen? |
| | Handlungskosten (*response costs*) | Was kostet mich die Handlung (Zeit, Geld, Mühe, Risiken)? |
| Ergebnis | Schutzmotivation | Absicht, die Schutzhandlung auszuführen |

Wichtig: Alle Bewältigungskonstrukte beziehen sich auf **eine bestimmte Schutzhandlung**. Die Items müssen diese Handlung immer konkret benennen.

### Was die Meta-Analysen sagen

Floyd, Prentice-Dunn und Rogers (2000) und Milne, Sheeran und Orbell (2000) haben PMT-Studien meta-analytisch zusammengefasst. Übereinstimmender Befund (sinngemäß, **Effektgrößen zu prüfen**): Die Bewältigungsvariablen, vor allem Selbstwirksamkeit, sagen Absichten besser vorher als die Bedrohungsvariablen; für tatsächliches Verhalten sind die Zusammenhänge schwächer als für Absichten.

### PMT bei Naturgefahren

Grothmann und Reusswig (2006) haben die PMT auf Hochwasser in Köln angewandt und um Erfahrung, Vertrauen in öffentlichen Schutz und *nicht-schützende Reaktionen* (Verleugnung, Wunschdenken, Fatalismus) erweitert. Grothmann und Patt (2005) haben ein ähnliches Modell (MPPACC) für Klimaanpassung formuliert. Bubeck, Botzen und Aerts (2012) fanden in ihrem Review, dass Risikowahrnehmung allein Vorsorgeverhalten bei Hochwasser schwach vorhersagt und Bewältigungsbewertung wichtiger ist. Kievik und Gutteling (2011) haben PMT-basiert untersucht, wie man niederländische Bürger zu Selbstschutz bei Hochwasser motiviert.

### Protective Action Decision Model (PADM)

Das PADM (Lindell & Perry, 2012) ist für unseren Fall vielleicht noch passender als die PMT, weil es genau die Faktoren enthält, die in unseren Vignetten variiert werden: **Umweltsignale** (*environmental cues*), **soziale Signale** (*social cues*, z. B. was Nachbarn tun) und **Warnungen**, dazu die Wahrnehmung der Informationsquelle (Glaubwürdigkeit der Behörden) und die Suche nach weiteren Informationen. Wer zu Stellen am DLR geht, die auf PMT aufbauen sollen, kann zeigen, dass er die PMT kennt *und* weiß, wo das PADM sie ergänzt.

### Furcht

In der ursprünglichen PMT spielt Furcht (*fear arousal*) eine Rolle, die über die Schweregradbewertung wirkt. Witte (1992) hat daraus das Extended Parallel Process Model entwickelt: Hohe Bedrohung bei niedriger Wirksamkeit führt eher zu Abwehr (*fear control*) als zu Schutzhandeln. Das ist für die Kipppunkt-Frage interessant: Ab welcher Bedrohung kippt Verhalten von „Vorsorge“ zu „Panikkauf“ oder „Rückzug“?

### Stromausfall-spezifische Literatur

- Rubin und Rogers (2019): Literaturübersicht zu Verhaltens- und psychischen Reaktionen der Bevölkerung bei großen Stromausfällen. Gute Quelle für Antwortoptionen und Szenariodetails.
- Ghanem, Mander und Gough (2016): qualitative Studie zur Resilienz von Haushalten bei sturmbedingten Stromausfällen in Großbritannien.
- Petermann et al. (2011): TAB-Bericht an den Bundestag zu den Folgen eines großräumigen, lang andauernden Stromausfalls in Deutschland. Wichtig für plausible Szenariodetails (z. B. Mobilfunk, Wasserversorgung, Tankstellen).

**Prüffragen:** Ist die Schutzhandlung, auf die sich die Bewältigungsitems beziehen, eindeutig benannt? Sind alle PMT-Konstrukte (inkl. *rewards*) abgedeckt oder bewusst ausgelassen? Werden Informationsquellen und Vertrauen (PADM) erhoben? Ist Furcht von Schweregrad getrennt?

---

## 12. Datenqualität online

### Aufmerksamkeitschecks

| Typ | Beispiel | Befunde |
|---|---|---|
| **Instructed Response Item (IRI)** | „Bitte wählen Sie hier ‚stimme eher nicht zu‘.“ | Gummer, Roßmann und Silber (2021) untersuchten Eigenschaften und Platzierung von IRIs in Web-Surveys. Meade und Craig (2012) empfehlen sie als einfachen Indikator. |
| **Instructional Manipulation Check (IMC)** | Längerer Text mit versteckter Anweisung | Oppenheimer, Meyvis und Davidenko (2009); Berinsky, Margolis und Sances (2014) zeigen, dass Unaufmerksamkeit mit Demografie korreliert. Wer IMC-Versager ausschließt, verändert also die Stichprobe. |
| **Selbstauskunft** | „Haben Sie ernsthaft teilgenommen?“ | Aust et al. (2013) zeigen, dass die Selbstauskunft „nicht ernsthaft“ mit schlechterer Datenqualität einhergeht. Reips empfiehlt, die Frage am **Anfang** zu stellen (dort sagt sie auch Abbruch vorher); wo Aust et al. sie platzierten, **zu prüfen**. |
| **Nicht-reaktive Indikatoren** | Bearbeitungszeit, Straightlining, Ausreißer | Leiner (2019) zeigt, dass ein relativer Geschwindigkeitsindex (*Relative Speed Index*) unsinnige Daten gut erkennt. Greszki, Meyer und Schoen (2015) untersuchten, wie sich das Entfernen zu schneller Antworten auf Ergebnisse auswirkt. Curran (2016) gibt einen Überblick über weitere Indizes. |

Kung, Kwok und Brown (2018) fanden, dass Aufmerksamkeitschecks die Validität der Skalen in ihren Studien nicht verschlechterten. Ward und Meade (2023) geben die aktuelle Übersicht mit Empfehlungen: mehrere Indikatoren kombinieren, Kriterien vorab festlegen (präregistrieren), Ausschlüsse transparent berichten.

### Vorsicht: Ausschluss nach Manipulationscheck

Aronow, Baron und Pinson (2019) zeigen formal: Wer Personen ausschließt, die einen **Manipulationscheck** nicht bestehen, kann die Randomisierung zerstören, weil das Bestehen selbst von der Experimentalbedingung abhängen kann. Montgomery, Nyhan und Torres (2018) zeigen das allgemein für alle Variablen, die *nach* der Manipulation erhoben werden. Aufmerksamkeitschecks **vor** der Manipulation sind unproblematisch.

### Fragebogenlänge

Galesic und Bosnjak (2009) zeigen in einem Experiment, dass längere angekündigte Dauer die Teilnahme senkt und dass Antworten auf Fragen gegen Ende des Fragebogens schneller, kürzer und gleichförmiger werden.

**Prüffragen:** Welche Checks liegen vor, welche nach der Manipulation? Werden Ausschlüsse nach Post-Treatment-Checks vorgenommen? Sind die Kriterien vorab festgelegt? Welche Fragen stehen am Ende, wo die Qualität sinkt?

---

## 13. Web- und Smartphone-Design

### Matrixfragen (Grids)

Matrixfragen sparen Platz, verleiten aber zu Straightlining und sind auf kleinen Bildschirmen schwer zu bedienen. Couper, Tourangeau, Conrad und Zhang (2013) haben Gestaltungsvarianten von Grids experimentell verglichen. Liu und Cernat (2018) fanden in einem Experiment, dass Matrixfragen mit vielen Antwortspalten zu schlechterer Datenqualität führen als Einzelfragen (**Details zu prüfen**).

### Smartphones

Ein großer Teil der Teilnehmenden an Online-Befragungen nutzt heute Smartphones. Couper, Antoun und Mavletova (2017) ordnen die Folgen im Total-Survey-Error-Rahmen ein; Antoun et al. (2018) leiten Gestaltungsregeln ab (u. a. eine Frage pro Bildschirm, kein horizontales Scrollen, große Klickflächen, wenig Text).

**Prüffragen:** Wie sieht jede Seite auf einem Smartphone aus? Gibt es Matrizen mit vielen Spalten? Muss man horizontal scrollen?

---

## 14. Stichprobe, Panels, Gewichtung

Die meisten Online-Befragungen nutzen **Online-Access-Panels**, also Personen, die sich selbst für Befragungen angemeldet haben. Der AAPOR-Bericht zu Online-Panels (Baker et al., 2010) und das Review von Cornesse et al. (2020) kommen zu dem Schluss, dass Wahrscheinlichkeitsstichproben im Mittel genauere Schätzungen liefern und dass Gewichtung die Verzerrung bei nicht-probabilistischen Stichproben nicht zuverlässig beseitigt. Für Zusammenhänge (Regressionskoeffizienten, Vignetteneffekte) ist das Problem meist kleiner als für Anteile und Mittelwerte, aber nicht null.

Für Deutschland gibt es probabilistische Online-Panels (z. B. GESIS Panel, German Internet Panel), die für wissenschaftliche Studien zugänglich sind (Zugangsbedingungen **zu prüfen**). Die GESIS-Guideline zur Gewichtung (Gabler et al., 2016) erklärt Designgewichte und Anpassungsgewichte (z. B. Raking an Mikrozensus-Randverteilungen).

Für vergleichbare Demografie-Fragen empfiehlt sich der Abgleich mit den **Demographischen Standards** des Statistischen Bundesamts (Ausgabe 2016). Wer nach denselben Kategorien fragt wie der Mikrozensus, kann direkt gewichten.

**Prüffragen:** Welche Stichprobe ist geplant? Welche Teilgruppen müssen ausreichend groß sein? Sind die Demografie-Fragen mit amtlichen Statistiken vergleichbar? Für welche Ergebnisse (Anteile vs. Effekte) ist die Stichprobe gut genug?

---

## 15. Pretest

Presser et al. (2004) geben einen Überblick über Methoden zum Testen von Fragen: Expertenreview, kognitive Interviews, Behavior Coding, Feldpretest, Split-Ballot-Experimente.

**Kognitive Interviews** (Willis, 2005; auf Deutsch Lenzner, Neuert & Otto, 2016): Einzelne Personen beantworten den Fragebogen und werden gebeten, laut zu denken oder werden gezielt nachgefragt (*probing*): „Was haben Sie sich unter ‚Anlaufstelle‘ vorgestellt?“, „Wie sind Sie auf 3 Tage gekommen?“. Ziel ist, die Schritte des Antwortprozesses (Kapitel 1) sichtbar zu machen.

**Web Probing** (Behr et al., 2017): Probing-Fragen direkt im Online-Fragebogen, z. B. nach einer Vignette ein offenes Feld „Bitte erklären Sie kurz, warum Sie sich so entschieden haben.“ Damit erreicht man in einem Online-Pretest viel mehr Personen als mit Interviews. Lenzner und Neuert (2017) haben verglichen, ob Web Probing ähnliche Ergebnisse liefert wie kognitive Interviews im persönlichen Gespräch.

**Prüffragen:** Welche Fragen sind die riskantesten und brauchen gezieltes Probing? Ist ein Split-Ballot-Vergleich für offene Designentscheidungen (Reihenfolge, Antwortformat) eingeplant?

---

## 16. Datenschutz und Forschungsethik

**Rechtsrahmen:** Datenschutz-Grundverordnung (DSGVO, Verordnung (EU) 2016/679). Für dieses Projekt relevant (Gesetzestext geprüft, **rechtliche Bewertung im Einzelfall durch die Datenschutzstelle**):

- **Art. 4 Nr. 5 DSGVO** definiert *Pseudonymisierung*: Daten können ohne Zusatzinformationen nicht mehr einer Person zugeordnet werden. Pseudonyme Daten bleiben personenbezogen. Erst **anonyme** Daten (Erwägungsgrund 26) fallen aus der DSGVO heraus. Ein Teilnahmecode, mit dem Survey und Spiel verknüpft werden, ist ein Pseudonym.
- **Art. 9 DSGVO** schützt *besondere Kategorien* personenbezogener Daten, darunter **Gesundheitsdaten**. Fragen zu regelmäßiger Medikamenteneinnahme oder zu strombetriebenen medizinischen Geräten sind Gesundheitsdaten. Ihre Verarbeitung braucht eine eigene Rechtsgrundlage, z. B. ausdrückliche Einwilligung (Art. 9 Abs. 2 lit. a) oder die Forschungsausnahme (Art. 9 Abs. 2 lit. j) mit nationalem Recht (in Deutschland § 27 BDSG).
- **Art. 89 DSGVO** regelt Garantien bei Verarbeitung zu Forschungszwecken (Datenminimierung, Pseudonymisierung).
- **Art. 13 DSGVO** legt fest, welche Informationen bei der Erhebung gegeben werden müssen (Verantwortlicher, Zweck, Rechtsgrundlage, Speicherdauer, Rechte der Betroffenen).

**Re-Identifizierung:** Kombinationen harmloser Merkmale (Alter in Jahren + PLZ-Region + Haushaltsgröße + Kinder + Gesundheitsmerkmal) können Personen in kleinen Gruppen identifizierbar machen. Das ist relevant für die Aussage „anonym“ und für die geplante Open-Data-Veröffentlichung (**rechtliche Einordnung zu prüfen**).

**Ethik:** Das Szenario kann bei Menschen, die auf Strom für medizinische Geräte angewiesen sind, Angst auslösen. Übliche Gegenmaßnahmen: Hinweis vorab, Möglichkeit zum Abbruch, Hinweis auf Hilfsangebote am Ende, Ethikvotum (am DLR sind die Zuständigkeiten **zu prüfen**).

**Prüffragen:** Stimmt die Aussage „anonym“? Werden Gesundheitsdaten erhoben, und ist die Einwilligung dafür ausdrücklich? Ist die Open-Data-Freigabe mit den erhobenen Merkmalen vereinbar? Gibt es Hilfsangebote für belastete Teilnehmende?

---

## 17. Literatur

Alle DOIs und Links wurden am 17.12.2026 aufgelöst.

### Testtheorie, Reliabilität, Validität

- AERA, APA & NCME (2014). *Standards for Educational and Psychological Testing.* American Educational Research Association. https://www.testingstandards.net/ (Buch, kein DOI; Ausgabe **zu prüfen**, eine Neuauflage ist angekündigt)
- Bergkvist, L., & Rossiter, J. R. (2007). The predictive validity of multiple-item versus single-item measures of the same constructs. *Journal of Marketing Research, 44*(2), 175–184. https://doi.org/10.1509/jmkr.44.2.175
- Boateng, G. O., Neilands, T. B., Frongillo, E. A., Melgar-Quiñonez, H. R., & Young, S. L. (2018). Best practices for developing and validating scales for health, social, and behavioral research: A primer. *Frontiers in Public Health, 6*, 149. https://doi.org/10.3389/fpubh.2018.00149
- Clark, L. A., & Watson, D. (2019). Constructing validity: New developments in creating objective measuring instruments. *Psychological Assessment, 31*(12), 1412–1427. https://doi.org/10.1037/pas0000626
- Cronbach, L. J. (1951). Coefficient alpha and the internal structure of tests. *Psychometrika, 16*(3), 297–334. https://doi.org/10.1007/BF02310555
- Cronbach, L. J., & Meehl, P. E. (1955). Construct validity in psychological tests. *Psychological Bulletin, 52*(4), 281–302. https://doi.org/10.1037/h0040957
- Dunn, T. J., Baguley, T., & Brunsden, V. (2014). From alpha to omega: A practical solution to the pervasive problem of internal consistency estimation. *British Journal of Psychology, 105*(3), 399–412. https://doi.org/10.1111/bjop.12046
- Flake, J. K., & Fried, E. I. (2020). Measurement schmeasurement: Questionable measurement practices and how to avoid them. *Advances in Methods and Practices in Psychological Science, 3*(4), 456–465. https://doi.org/10.1177/2515245920952393
- Flake, J. K., Pek, J., & Hehman, E. (2017). Construct validation in social and personality research: Current practice and recommendations. *Social Psychological and Personality Science, 8*(4), 370–378. https://doi.org/10.1177/1948550617693063
- Hu, L., & Bentler, P. M. (1999). Cutoff criteria for fit indexes in covariance structure analysis. *Structural Equation Modeling, 6*(1), 1–55. https://doi.org/10.1080/10705519909540118
- Marsh, H. W., Hau, K.-T., & Wen, Z. (2004). In search of golden rules. *Structural Equation Modeling, 11*(3), 320–341. https://doi.org/10.1207/s15328007sem1103_2
- McNeish, D. (2018). Thanks coefficient alpha, we'll take it from here. *Psychological Methods, 23*(3), 412–433. https://doi.org/10.1037/met0000144
- Messick, S. (1995). Validity of psychological assessment. *American Psychologist, 50*(9), 741–749. https://doi.org/10.1037/0003-066X.50.9.741
- Moosbrugger, H., & Kelava, A. (Hrsg.) (2020). *Testtheorie und Fragebogenkonstruktion* (3. Aufl.). Springer. https://doi.org/10.1007/978-3-662-61532-4
- Putnick, D. L., & Bornstein, M. H. (2016). Measurement invariance conventions and reporting. *Developmental Review, 41*, 71–90. https://doi.org/10.1016/j.dr.2016.06.004
- Rhemtulla, M., Brosseau-Liard, P. É., & Savalei, V. (2012). When can categorical variables be treated as continuous? *Psychological Methods, 17*(3), 354–373. https://doi.org/10.1037/a0029315
- Sijtsma, K. (2009). On the use, the misuse, and the very limited usefulness of Cronbach's alpha. *Psychometrika, 74*(1), 107–120. https://doi.org/10.1007/s11336-008-9101-0
- Steinmetz, H., Schmidt, P., Tina-Booh, A., Wieczorek, S., & Schwartz, S. H. (2009). Testing measurement invariance using multigroup CFA. *Quality & Quantity, 43*(4), 599–616. https://doi.org/10.1007/s11135-007-9143-x

### Antwortprozess, Formulierung, Formate, Antworttendenzen

- Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research: A cross-national investigation. *Journal of Marketing Research, 38*(2), 143–156. https://doi.org/10.1509/jmkr.38.2.143.18840
- Bogner, K., & Landrock, U. (2015). *Antworttendenzen in standardisierten Umfragen* (GESIS Survey Guidelines). https://doi.org/10.15465/gesis-sg_016
- Krosnick, J. A. (1991). Response strategies for coping with the cognitive demands of attitude measures in surveys. *Applied Cognitive Psychology, 5*(3), 213–236. https://doi.org/10.1002/acp.2350050305
- Krosnick, J. A., & Alwin, D. F. (1987). An evaluation of a cognitive theory of response-order effects in survey measurement. *Public Opinion Quarterly, 51*(2), 201–219. https://doi.org/10.1086/269029
- Krosnick, J. A., Holbrook, A. L., Berent, M. K., Carson, R. T., et al. (2002). The impact of "no opinion" response options on data quality. *Public Opinion Quarterly, 66*(3), 371–403. https://doi.org/10.1086/341394
- Krumpal, I. (2013). Determinants of social desirability bias in sensitive surveys: A literature review. *Quality & Quantity, 47*(4), 2025–2047. https://doi.org/10.1007/s11135-011-9640-9
- Lenzner, T., Kaczmirek, L., & Lenzner, A. (2010). Cognitive burden of survey questions and response times: A psycholinguistic experiment. *Applied Cognitive Psychology, 24*(7), 1003–1020. https://doi.org/10.1002/acp.1602
- Lenzner, T., & Menold, N. (2015). *Frageformulierung* (GESIS Survey Guidelines). https://doi.org/10.15465/gesis-sg_017
- Manski, C. F. (2004). Measuring expectations. *Econometrica, 72*(5), 1329–1376. https://doi.org/10.1111/j.1468-0262.2004.00537.x
- Menold, N., & Bogner, K. (2014). *Gestaltung von Ratingskalen in Fragebögen* (GESIS Survey Guidelines). https://doi.org/10.15465/sdm-sg_015
- Paulhus, D. L. (1991). Measurement and control of response bias. In J. P. Robinson, P. R. Shaver & L. S. Wrightsman (Hrsg.), *Measures of Personality and Social Psychological Attitudes* (S. 17–59). Academic Press. https://doi.org/10.1016/B978-0-12-590241-0.50006-X
- Podsakoff, P. M., MacKenzie, S. B., Lee, J.-Y., & Podsakoff, N. P. (2003). Common method biases in behavioral research. *Journal of Applied Psychology, 88*(5), 879–903. https://doi.org/10.1037/0021-9010.88.5.879
- Porst, R. (2014). *Fragebogen: Ein Arbeitsbuch* (4. Aufl.). Springer VS. https://doi.org/10.1007/978-3-658-02118-4
- Revilla, M. A., Saris, W. E., & Krosnick, J. A. (2014). Choosing the number of categories in agree–disagree scales. *Sociological Methods & Research, 43*(1), 73–97. https://doi.org/10.1177/0049124113509605
- Saris, W. E., Revilla, M., Krosnick, J. A., & Shaeffer, E. M. (2010). Comparing questions with agree/disagree response options to questions with item-specific response options. *Survey Research Methods, 4*(1), 61–79. https://doi.org/10.18148/srm/2010.v4i1.2682
- Schuman, H., & Presser, S. (1981). *Questions and Answers in Attitude Surveys.* Academic Press. (Buch; über Rezension auffindbar: https://doi.org/10.2307/3151742)
- Schwarz, N. (1999). Self-reports: How the questions shape the answers. *American Psychologist, 54*(2), 93–105. https://doi.org/10.1037/0003-066X.54.2.93
- Schwarz, N., Knäuper, B., Hippler, H.-J., Noelle-Neumann, E., & Clark, L. (1991). Rating scales: Numeric values may change the meaning of scale labels. *Public Opinion Quarterly, 55*(4), 570–582. https://doi.org/10.1086/269282
- Tourangeau, R., & Rasinski, K. A. (1988). Cognitive processes underlying context effects in attitude measurement. *Psychological Bulletin, 103*(3), 299–314. https://doi.org/10.1037/0033-2909.103.3.299
- Tourangeau, R., Rips, L. J., & Rasinski, K. (2000). *The Psychology of Survey Response.* Cambridge University Press. https://doi.org/10.1017/CBO9780511819322
- Van Vaerenbergh, Y., & Thomas, T. D. (2013). Response styles in survey research: A literature review of antecedents, consequences, and remedies. *International Journal of Public Opinion Research, 25*(2), 195–217. https://doi.org/10.1093/ijpor/eds021
- Weijters, B., & Baumgartner, H. (2012). Misresponse to reversed and negated items in surveys: A review. *Journal of Marketing Research, 49*(5), 737–747. https://doi.org/10.1509/jmr.11.0368

### Vignetten, Experimente, hypothetisches Verhalten

- Aguinis, H., & Bradley, K. J. (2014). Best practice recommendations for designing and implementing experimental vignette methodology studies. *Organizational Research Methods, 17*(4), 351–371. https://doi.org/10.1177/1094428114547952
- Aronow, P. M., Baron, J., & Pinson, L. (2019). A note on dropping experimental subjects who fail a manipulation check. *Political Analysis, 27*(4), 572–589. https://doi.org/10.1017/pan.2019.5
- Atzmüller, C., & Steiner, P. M. (2010). Experimental vignette studies in survey research. *Methodology, 6*(3), 128–138. https://doi.org/10.1027/1614-2241/a000014
- Auspurg, K., & Hinz, T. (2015). *Factorial Survey Experiments.* SAGE. https://doi.org/10.4135/9781483398075
- Dülmer, H. (2007). Experimental plans in factorial surveys: Random or quota design? *Sociological Methods & Research, 35*(3), 382–409. https://doi.org/10.1177/0049124106292367
- Hainmueller, J., Hangartner, D., & Yamamoto, T. (2015). Validating vignette and conjoint survey experiments against real-world behavior. *PNAS, 112*(8), 2395–2400. https://doi.org/10.1073/pnas.1416587112
- Horiuchi, Y., Markovich, Z., & Yamamoto, T. (2022). Does conjoint analysis mitigate social desirability bias? *Political Analysis, 30*(4), 535–549. https://doi.org/10.1017/pan.2021.30
- Jahedi, S., & Méndez, F. (2014). On the advantages and disadvantages of subjective measures. *Journal of Economic Behavior & Organization, 98*, 97–114. https://doi.org/10.1016/j.jebo.2013.12.016
- Montgomery, J. M., Nyhan, B., & Torres, M. (2018). How conditioning on posttreatment variables can ruin your experiment and what to do about it. *American Journal of Political Science, 62*(3), 760–775. https://doi.org/10.1111/ajps.12357
- Nisbett, R. E., & Wilson, T. D. (1977). Telling more than we can know: Verbal reports on mental processes. *Psychological Review, 84*(3), 231–259. https://doi.org/10.1037/0033-295X.84.3.231
- Sauer, C., Auspurg, K., Hinz, T., & Liebig, S. (2011). The application of factorial surveys in general population samples: The effects of respondent age and education on response times and response consistency. *Survey Research Methods, 5*(3), 89–102. https://doi.org/10.18148/srm/2011.v5i3.4625
- Sheeran, P. (2002). Intention–behavior relations: A conceptual and empirical review. *European Review of Social Psychology, 12*(1), 1–36. https://doi.org/10.1080/14792772143000003
- Sheeran, P., & Webb, T. L. (2016). The intention–behavior gap. *Social and Personality Psychology Compass, 10*(9), 503–518. https://doi.org/10.1111/spc3.12265
- Singer, J. D., & Willett, J. B. (1993). It's about time: Using discrete-time survival analysis to study duration and the timing of events. *Journal of Educational Statistics, 18*(2), 155–195. https://doi.org/10.3102/10769986018002155
- Wallander, L. (2009). 25 years of factorial surveys in sociology: A review. *Social Science Research, 38*(3), 505–520. https://doi.org/10.1016/j.ssresearch.2009.03.004

### PMT, Schutzverhalten, Stromausfall

- Bubeck, P., Botzen, W. J. W., & Aerts, J. C. J. H. (2012). A review of risk perceptions and other factors that influence flood mitigation behavior. *Risk Analysis, 32*(9), 1481–1495. https://doi.org/10.1111/j.1539-6924.2011.01783.x
- Floyd, D. L., Prentice-Dunn, S., & Rogers, R. W. (2000). A meta-analysis of research on protection motivation theory. *Journal of Applied Social Psychology, 30*(2), 407–429. https://doi.org/10.1111/j.1559-1816.2000.tb02323.x
- Ghanem, D. A., Mander, S., & Gough, C. (2016). "I think we need to get a better generator": Household resilience to disruption to power supply during storm events. *Energy Policy, 92*, 171–180. https://doi.org/10.1016/j.enpol.2016.02.003
- Grothmann, T., & Patt, A. (2005). Adaptive capacity and human cognition: The process of individual adaptation to climate change. *Global Environmental Change, 15*(3), 199–213. https://doi.org/10.1016/j.gloenvcha.2005.01.002
- Grothmann, T., & Reusswig, F. (2006). People at risk of flooding: Why some residents take precautionary action while others do not. *Natural Hazards, 38*(1–2), 101–120. https://doi.org/10.1007/s11069-005-8604-6
- Huang, S.-K., Lindell, M. K., & Prater, C. S. (2016). Who leaves and who stays? A review and statistical meta-analysis of hurricane evacuation studies. *Environment and Behavior, 48*(8), 991–1029. https://doi.org/10.1177/0013916515578485
- Kang, J. E., Lindell, M. K., & Prater, C. S. (2007). Hurricane evacuation expectations and actual behavior in Hurricane Lili. *Journal of Applied Social Psychology, 37*(4), 887–903. https://doi.org/10.1111/j.1559-1816.2007.00191.x
- Kievik, M., & Gutteling, J. M. (2011). Yes, we can: Motivate Dutch citizens to engage in self-protective behavior with regard to flood risks. *Natural Hazards, 59*(3), 1475–1490. https://doi.org/10.1007/s11069-011-9845-1
- Lindell, M. K., & Perry, R. W. (2012). The protective action decision model: Theoretical modifications and additional evidence. *Risk Analysis, 32*(4), 616–632. https://doi.org/10.1111/j.1539-6924.2011.01647.x
- Maddux, J. E., & Rogers, R. W. (1983). Protection motivation and self-efficacy: A revised theory of fear appeals and attitude change. *Journal of Experimental Social Psychology, 19*(5), 469–479. https://doi.org/10.1016/0022-1031(83)90023-9
- Milne, S., Sheeran, P., & Orbell, S. (2000). Prediction and intervention in health-related behavior: A meta-analytic review of protection motivation theory. *Journal of Applied Social Psychology, 30*(1), 106–143. https://doi.org/10.1111/j.1559-1816.2000.tb02308.x
- Petermann, T., Bradke, H., Lüllmann, A., Poetzsch, M., & Riehm, U. (2011). *Was bei einem Blackout geschieht: Folgen eines langandauernden und großflächigen Stromausfalls* (Studien des Büros für Technikfolgen-Abschätzung beim Deutschen Bundestag, 33). edition sigma/Nomos. https://doi.org/10.5771/9783845270210
- Prentice-Dunn, S., & Rogers, R. W. (1986). Protection motivation theory and preventive health: Beyond the health belief model. *Health Education Research, 1*(3), 153–161. https://doi.org/10.1093/her/1.3.153
- Rogers, R. W. (1975). A protection motivation theory of fear appeals and attitude change. *The Journal of Psychology, 91*(1), 93–114. https://doi.org/10.1080/00223980.1975.9915803
- Rubin, G. J., & Rogers, M. B. (2019). Behavioural and psychological responses of the public during a major power outage: A literature review. *International Journal of Disaster Risk Reduction, 38*, 101226. https://doi.org/10.1016/j.ijdrr.2019.101226
- Witte, K. (1992). Putting the fear back into fear appeals: The extended parallel process model. *Communication Monographs, 59*(4), 329–349. https://doi.org/10.1080/03637759209376276

### Online-Datenqualität, Web-Design, Stichprobe, Pretest

- Antoun, C., Katz, J., Argueta, J., & Wang, L. (2018). Design heuristics for effective smartphone questionnaires. *Social Science Computer Review, 36*(5), 557–574. https://doi.org/10.1177/0894439317727072
- Aust, F., Diedenhofen, B., Ullrich, S., & Musch, J. (2013). Seriousness checks are useful to improve data validity in online research. *Behavior Research Methods, 45*(2), 527–535. https://doi.org/10.3758/s13428-012-0265-2
- Baker, R., Blumberg, S. J., Brick, J. M., et al. (2010). Research synthesis: AAPOR report on online panels. *Public Opinion Quarterly, 74*(4), 711–781. https://doi.org/10.1093/poq/nfq048
- Behr, D., Meitinger, K., Braun, M., & Kaczmirek, L. (2017). *Web probing – implementing probing techniques from cognitive interviewing in web surveys with the goal to assess the validity of survey questions* (GESIS Survey Guidelines). https://doi.org/10.15465/gesis-sg_en_023
- Berinsky, A. J., Margolis, M. F., & Sances, M. W. (2014). Separating the shirkers from the workers? Making sure respondents pay attention on self-administered surveys. *American Journal of Political Science, 58*(3), 739–753. https://doi.org/10.1111/ajps.12081
- Cornesse, C., Blom, A. G., Dutwin, D., Krosnick, J. A., et al. (2020). A review of conceptual approaches and empirical evidence on probability and nonprobability sample survey research. *Journal of Survey Statistics and Methodology, 8*(1), 4–36. https://doi.org/10.1093/jssam/smz041
- Couper, M. P., Antoun, C., & Mavletova, A. (2017). Mobile web surveys: A total survey error perspective. In P. P. Biemer et al. (Hrsg.), *Total Survey Error in Practice* (S. 133–154). Wiley. https://doi.org/10.1002/9781119041702.ch7
- Couper, M. P., Tourangeau, R., Conrad, F. G., & Zhang, C. (2013). The design of grids in web surveys. *Social Science Computer Review, 31*(3), 322–345. https://doi.org/10.1177/0894439312469865
- Curran, P. G. (2016). Methods for the detection of carelessly invalid responses in survey data. *Journal of Experimental Social Psychology, 66*, 4–19. https://doi.org/10.1016/j.jesp.2015.07.006
- Gabler, S., Kolb, J.-P., Sand, M., & Zins, S. (2016). *Gewichtung* (GESIS Survey Guidelines). https://doi.org/10.15465/gesis-sg_en_007
- Galesic, M., & Bosnjak, M. (2009). Effects of questionnaire length on participation and indicators of response quality in a web survey. *Public Opinion Quarterly, 73*(2), 349–360. https://doi.org/10.1093/poq/nfp031
- Greszki, R., Meyer, M., & Schoen, H. (2015). Exploring the effects of removing "too fast" responses and respondents from web surveys. *Public Opinion Quarterly, 79*(2), 471–503. https://doi.org/10.1093/poq/nfu058
- Groves, R. M., & Lyberg, L. (2010). Total survey error: Past, present, and future. *Public Opinion Quarterly, 74*(5), 849–879. https://doi.org/10.1093/poq/nfq065
- Gummer, T., Roßmann, J., & Silber, H. (2021). Using instructed response items as attention checks in web surveys: Properties and implementation. *Sociological Methods & Research, 50*(1), 238–264. https://doi.org/10.1177/0049124118769083
- Kung, F. Y. H., Kwok, N., & Brown, D. J. (2018). Are attention check questions a threat to scale validity? *Applied Psychology, 67*(2), 264–283. https://doi.org/10.1111/apps.12108
- Leiner, D. J. (2019). Too fast, too straight, too weird: Non-reactive indicators for meaningless data in internet surveys. *Survey Research Methods, 13*(3), 229–248. https://doi.org/10.18148/srm/2019.v13i3.7403
- Lenzner, T., & Neuert, C. E. (2017). Pretesting survey questions via web probing – Does it produce similar results to face-to-face cognitive interviewing? *Survey Practice, 10*(4). https://doi.org/10.29115/SP-2017-0020
- Lenzner, T., Neuert, C., & Otto, W. (2016). *Kognitives Pretesting* (GESIS Survey Guidelines). https://doi.org/10.15465/gesis-sg_010
- Liu, M., & Cernat, A. (2018). Item-by-item versus matrix questions: A web survey experiment. *Social Science Computer Review, 36*(6), 690–706. https://doi.org/10.1177/0894439316674459
- Meade, A. W., & Craig, S. B. (2012). Identifying careless responses in survey data. *Psychological Methods, 17*(3), 437–455. https://doi.org/10.1037/a0028085
- Oppenheimer, D. M., Meyvis, T., & Davidenko, N. (2009). Instructional manipulation checks: Detecting satisficing to increase statistical power. *Journal of Experimental Social Psychology, 45*(4), 867–872. https://doi.org/10.1016/j.jesp.2009.03.009
- Presser, S., Couper, M. P., Lessler, J. T., Martin, E., Martin, J., Rothgeb, J. M., & Singer, E. (2004). Methods for testing and evaluating survey questions. *Public Opinion Quarterly, 68*(1), 109–130. (Hier geprüft ist die gleichnamige Buchfassung, Kapitel 1: https://doi.org/10.1002/0471654728.ch1; Zeitschriftenfassung **zu prüfen**)
- Ward, M. K., & Meade, A. W. (2023). Dealing with careless responding in survey data: Prevention, identification, and recommended best practices. *Annual Review of Psychology, 74*, 577–596. https://doi.org/10.1146/annurev-psych-040422-045007
- Willis, G. B. (2005). *Cognitive Interviewing: A Tool for Improving Questionnaire Design.* SAGE. https://doi.org/10.4135/9781412983655

### Recht, amtliche Standards, Werkzeuge

- Verordnung (EU) 2016/679 (Datenschutz-Grundverordnung). https://eur-lex.europa.eu/eli/reg/2016/679/oj
- Statistisches Bundesamt (Hrsg.) (2016). *Demographische Standards, Ausgabe 2016* (Statistik und Wissenschaft, Band 17). https://www.statistischebibliothek.de/mir/servlets/MCRFileNodeServlet/DEMonografie_derivate_00001549/Band17_DemographischeStandards1030817169004.pdf
- SoSci Survey Hilfe: Randomisierung mit Urnen. https://www.soscisurvey.de/help/doku.php/en:create:random_urns
- SoSci Survey Hilfe: `urnDraw()`. https://www.soscisurvey.de/help/doku.php/en:create:functions:urndraw
