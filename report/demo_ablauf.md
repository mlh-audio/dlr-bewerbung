# Vorführung im Gespräch: 5 Minuten

**Vorbereitung (vor dem Gespräch):**
- Laptop am Strom, Benachrichtigungen aus, Browser-Zoom 100 %.
- Drei Tabs offen: `st_augustin/sankt_augustin_karte.html`, `report/report.md`, `web/index.html`.
  Grafiken griffbereit: `ergebnisse/13_resilienzkurve.png`, `21_kapazitaetsbedarf.png`,
  `22_compound_leiter.png`, `23_bbk_dosis_wirkung.png`, `validierung/V1_muster_ampel.png`.
- Die Web-Demo rechnet noch auf dem Gitter mit 2.500 Agenten und der alten Oberfläche; für Zahlen
  den Bericht und die Karte nehmen.
- Ein Terminal im Projektordner, Spiel einmal vorher gestartet: `.venv/bin/python game/spiel.py`.
- Beide HTML-Dateien laufen offline. Falls der Beamer streikt: `report/bilder/` hat Screenshots.
- Die Zahlen in der Web-Demo gelten für den voreingestellten Lauf (`web/README.md`, Abschnitt
  „Bedienung“); über viele Läufe gemittelt weichen sie leicht ab.

**Erster Satz (immer):** „Alle Verhaltensdaten hier sind simuliert. Ich zeige die Methode, keine Aussagen über echte Menschen.“

**Theorie in zwei Sätzen (PMT und PADM):** „Das PADM von Lindell und Perry beschreibt den Weg der
Warnung: Kommt sie über einen funktionierenden Kanal an, wird sie beachtet und verstanden? Erst dann
bewertet der Mensch nach der Protection Motivation Theory Bedrohung und eigene Bewältigung, und
diese Bewertung entscheidet, ob er gezielt handelt, sich erst informiert, abwartet oder maladaptiv
reagiert, also hortet oder verdrängt.“

## Ablauf (gegliedert nach den vier Resilienzfähigkeiten)

| Zeit | Was ich zeige | Was ich sage (Kern) |
|---|---|---|
| 0:00–0:30 | Pipeline-Diagramm in `README.md`, dann `report/bilder/pmt_padm_kette.png` | „Ich habe die Kette aus Ihrer Anzeige einmal komplett gebaut: Survey und Serious Game, Mixed Model, Parameter, agentenbasiertes Modell, Kipppunkte. Szenario: 72 Stunden Stromausfall, dann Compound Events. Theorie: die PMT, eingebettet ins PADM.“ (dann die zwei Theorie-Sätze oben) „Die Ergebnisse habe ich nach den vier Fähigkeiten aus Ihrem Resilienz-Framework geordnet: Überwachen, Antizipieren, Reagieren, Lernen.“ |
| 0:30–1:00 | Spiel kurz (2–3 Runden) | „Das Spiel misst Verhalten statt Absicht, denn beide Theorien sagen Absichten besser vorher als Verhalten. Survey und Spiel sind über einen Teilnahmecode verknüpft. Im Hazardmodell zeigt sich: Im Spiel handeln Leute früher als im Fragebogen. Das schätze ich als eigenen Parameter, mit Random Intercept, denn ohne ihn verschwand der Effekt in einer früheren Fassung fast, weil schnelle Spieler aus dem Log fallen.“ |
| 1:00–1:45 | **Überwachen:** Karte Sankt Augustin, Grundszenario R0 abspielen; dann `13_resilienzkurve.png` | „Das sind alle 56.060 Einwohnerinnen und Einwohner von Sankt Augustin als synthetische Bevölkerung, gebaut aus dem Mikrozensus-Campus-File und auf den Zensus 2022 gewichtet. Jede Person durchläuft jede Stunde die PADM-Kette mit der geschätzten Rate. Der Engpass ist die Versorgung: Weil kaum ein Laden Notstrom hat, ist rund ein Viertel mindestens 12 Stunden am Stück ohne Essen oder Wasser. Und das Leistungsmaß bestimmt das Urteil mit: Die Infrastruktur verliert rund 62 Stunden Servicegrad, die Bevölkerung rund 17 Stunden Versorgung, weil sie Vorräte hat.“ |
| 1:45–2:45 | **Antizipieren:** `21_kapazitaetsbedarf.png`, dann `22_compound_leiter.png` | „Früher hatte ich die Kapazität der Leuchttürme so gesetzt, dass das Grundszenario knapp unter einem Kipppunkt lag. Das war ein Zirkelschluss. Jetzt ist sie hergeleitet, vier Kräfte, und die Nutzung ist an Berlin 2025 kalibriert. Die Frage dreht sich um: Wie viel bräuchte man? Rund zwei Kräfte je Leuchtturm. Mit robustem Mobilfunk drei, weil mehr Menschen von den Leuchttürmen erfahren. Einen Kipppunkt im strengen Sinn finde ich nicht: Nach einem Ausfall erholt sich die Schlange sofort, keine Hysterese. Und Compound Events: Im vollständigen 2⁴-Design ist der Überschuss leicht negativ, die Stressoren überlappen. Das gilt unter den Kopplungen, die ich modelliert habe.“ |
| 2:45–3:45 | **Reagieren:** `22_compound_leiter.png` unten, dann `23_bbk_dosis_wirkung.png` | „Vier Hebel, je auf das Grundszenario und den Worst Case. Vorsorge nach BBK ist mit Abstand der stärkste: knapp 15 Stunden weniger Versorgungsverlust. Besonnenheit wirkt im Worst Case fast dreimal so stark wie im Normalfall. Robuster Mobilfunk hilft der Warnkette, kaum der Versorgung. Und die Dosis-Wirkung: Der Anteil, der 12 Stunden unversorgt ist, fällt fast linear; unter 5 % kommt man erst, wenn rund 80 % der Haushalte vorsorgen. Beim Notstrom gilt: Ohne Diesel-Nachschub verschiebt er das Problem nur.“ |
| 3:45–4:30 | **Lernen:** `validierung/V1_muster_ampel.png`, kurz `lagebild_bayes.png` | „Die Validierung habe ich vorher festgelegt und mit Prüfwert eingefroren: zehn Muster aus sechs Ereignissen, von Berlin bis Münsterland. Keins ist rot. Die gelben zeigen in eine Richtung: Das Modell informiert zu schnell und schickt selbst nach der Kalibrierung dreimal so viele Menschen zum Leuchtturm wie in Berlin. Inspiriert von ERIMap schätzt ein Bayes-Update aus ungenauen Lagemeldungen die Ansteckung und sagt eine kritische Versorgungslage vorher; ein kleines Bayes'sches Netz zeigt, dass man fehlenden Notstrom an Überlastungen erkennt, einen Netzausfall eher an der Warnkette.“ |
| 4:30–5:00 | Power-Analyse / Fragebogen, `report/odd.md` | „Der nächste Schritt wäre echt erheben: etwa 1.000 Befragte mit drei Vignetten. Der Fragebogen steht in SoSci, jeder Modellparameter ist einer Frage zugeordnet. Das Modell ist nach ODD+D beschrieben, die Prüfung nach TRACE.“ |

**Wenn nur 2 Minuten Zeit sind:** Karte (R0 abspielen) + Satz zum Leistungsmaß + Hebel und Dosis-Wirkung (`23_bbk_dosis_wirkung.png`).

## Bezug zu Ihrer Abteilung

*Grundlage sind nur Projektbeschreibungen und Abstracts (`kontext/lichte_forschung.md`), nicht die
Volltexte. Deshalb sage ich überall „inspiriert von“ und behaupte nichts über Inhalte, die ich
nicht kenne.*

- **PreKris:** Inspiriert von den Service-Abhängigkeitsmodellen hängt im Modell die Kapazität von
  Läden, Tankstellen und Apotheken vom Notstrom ab (mit Kaskade, wenn der Diesel ausgeht), und das Modell
  gibt Autofahrten pro Stunde aus, als mögliche Schnittstelle zu einer agentenbasierten
  Verkehrsnachfragemodellierung, wie sie in PreKris das DLR-Institut für Verkehrsforschung beiträgt.
- **Framework for Operational Resilience Management (Lichte, Sill Torres & Engler, 2022):**
  Web-Demo, READMEs und Bericht sind nach den vier Fähigkeiten Überwachen, Antizipieren, Reagieren
  und Lernen gegliedert; die Zuordnung der Projektteile ist meine eigene.
- **Resilienz messen:** Das Modell berechnet eine Resilienzkurve mit Tiefe, Dauer und Fläche des
  Leistungsverlusts, für zwei Leistungsmaße. Dass beide Maße dasselbe Szenario sehr unterschiedlich
  bewerten, passt zu der Frage, die Halekotte, Mentges & Lichte (2024) schon im Titel stellen
  („Do we practice what we preach?“).
- **ERIMap:** Inspiriert von der Idee, Beobachtungen im Einsatz laufend per Bayes zu verarbeiten,
  schätzt `08_lagebild_bayes.py` aus gemeldeten Schlangenlängen die soziale Ansteckung und sagt
  eine kritische Versorgungslage vorher, bewusst einfach mit einem Parameter auf einem Gitter. Dazu kommt ein kleines,
  statisches Bayes'sches Netz (`10_bayes_netz.py`) aus ABM-Läufen für Prognose und Diagnose. Beides
  ist nicht ERIMap nachgebaut; ich kenne davon nur Titel und Kurzbeschreibung.

**Sprechhinweis:** Nicht so tun, als kenne ich die Volltexte. Besser als Frage formulieren: „Wie
wählen Sie im Framework das Leistungsmaß?“ oder „Welche Beobachtungen verarbeitet ERIMap im Einsatz?“

## Fünf wahrscheinliche Fachfragen (Dr. Lichte) mit Antwortskizzen

### 1. „Wie belastbar ist es, Verhalten aus hypothetischen Vignetten abzuleiten?“
- Ehrlich: Vignetten messen Absicht, nicht Verhalten, und PMT wie PADM sagen Absichten besser
  vorher als Verhalten. Genau deshalb das Serious Game als zweite Quelle, über den Teilnahmecode mit
  denselben Personen verknüpft.
- Den Unterschied schätze ich als eigenen Parameter und nenne ihn **Format-Effekt**: Er zeigt, dass
  die Erhebungsform das Ergebnis verschiebt (mit Survey-Niveau 2 Stunden weniger
  Versorgungsverlust), nicht, welches Format echtes Verhalten trifft.
- Dazu die präregistrierte Validierung an sechs Ereignissen: kein Muster rot, aber das Modell
  informiert zu schnell und schickt zu viele zum Leuchtturm. Das ist Plausibilität, keine
  Bestätigung.

### 2. „Warum ein agentenbasiertes Modell und nicht ein Nachfragemodell auf Aggregatebene?“
- Mechanismen, die erst auf Individualebene entstehen: soziale Ansteckung über Nachbarn,
  Heterogenität (Random Intercept, Haushalte, Alter, Auto, Vorrat), Ausverkauf als Umweltreiz für
  andere, Suchverkehr nach Aufgeben.
- Die synthetische Bevölkerung macht Gruppen sichtbar, die ein Aggregatmodell glättet: ältere
  Menschen ohne Auto, Haushalte mit Kindern, Menschen mit Geräten.
- Das ABM liefert Größen, die ein Aggregatmodell braucht: Nachfrage je Ort und Stunde, Autofahrten
  pro Stunde als Eingang für ein Verkehrsmodell.
- Aber: Ein ABM hat viele Freiheitsgrade. Deshalb geschätzte und gesetzte Werte getrennt, ein
  Annahmen-Register mit Prüfstatus, Morris und Sobol für die gesetzten Annahmen.

### 3. „Wie definieren Sie einen Kipppunkt, und ist das wirklich ein Tipping Point?“
- Operational: Der Leuchtturm ist drei Stunden am Stück über Kapazität (K > 1). Läden sind mit
  realistischem Notstrom immer überlastet; der Leuchtturm ist das, was die Stadt planen kann.
- Mit hergeleiteter Kapazität finde ich über den sozialen Einfluss bis zum Dreifachen **keine**
  Schwelle. Den Puls-Test habe ich gemacht: Fällt der Leuchtturm 6 Stunden aus, ist die Schlange
  spätestens eine Stunde nach Wiederöffnung zurück, auch bei dreifachem Einfluss. Also monostabil,
  eine Überlastschwelle, kein Kipppunkt mit Hysterese.
- Die früheren Kipppunkte hingen an einer Kapazität, die ich selbst knapp darunter gesetzt hatte.
  Das war ein Zirkelschluss; deshalb jetzt die umgekehrte Frage nach dem Kapazitätsbedarf.
- Eine echte Kaskade könnte eine Schwellenverteilung nach Granovetter erzeugen. Die könnte man aus
  den Nachbarn-Vignetten je Person schätzen; das ist ein nächster Schritt.

### 4. „Wie würden Sie Compound Events oder konsekutive Krisen empirisch erheben?“
- Im Modell: Szenario-Leiter von einzelnen Stressoren zum Worst Case und ein vollständiges
  2⁴-Design mit 20 gepaarten Läufen je Zelle. Der Compound-Überschuss ist leicht negativ: Wer wegen
  des Herdeneffekts schon unterwegs ist, kann durch eine späte Warnung nicht noch später losgehen.
- Ehrlich: Das gilt unter den Kopplungen, die ich gebaut habe. Kälte wirkt bei mir nicht auf Akkus,
  Masten oder Einsätze. Mit diesen Kopplungen könnte der Überschuss positiv werden.
- Erheben: Im Fragebogen gibt es einen gekreuzten Vignettenblock Handynetz × Kältewelle, damit die
  Interaktion schätzbar ist. Im Spiel ließen sich Krisen-Sequenzen randomisieren, wie jetzt schon
  der Warnzeitpunkt und die Kältewelle.

### 5. „Was bräuchte es, um das an einen digitalen Zwilling oder an PreKris anzubinden?“
- Zwei Schnittstellen sind angelegt: Nachfrage je Einrichtung und Stunde und Autofahrten pro
  Stunde nach Ziel (`ergebnisse/verkehrsnachfrage.csv`). Zurück bräuchte das Modell Kapazitäten
  und Ausfälle aus Infrastrukturmodellen; heute sind Notstrom und Diesel nur Annahmen.
- Räumlich: Fahrzeiten und Staus statt reiner Weglängen, offene Gemeindegrenzen, Tagesbevölkerung
  und Pendler zusätzlich zur Wohnbevölkerung.
- Methodisch: echte Erhebung, dann die präregistrierte Validierung unverändert neu laufen lassen;
  Unsicherheit über die Parameter-Posterior statt Punktschätzer (das Lagebild-Skript ist ein erster
  Schritt).
- Ich würde es bewusst nicht „digitalen Zwilling“ nennen: Es ist ein räumlich verankertes ABM.

## Was ich nicht behaupte
- Keine echten Zahlen über Sankt Augustin oder die deutsche Bevölkerung. Die Bevölkerungsstruktur
  ist echt (Zensus, Campus-File), das Verhalten simuliert.
- Keine Empfehlung gegen Warnungen. Dass der Versorgungsverlust ohne Warnung kleiner ist, liegt im
  Modell daran, dass Gewarnte früher die wenigen offenen Läden leeren; Notruf, Wasser und Wärme am
  Leuchtturm bildet der Versorgungsgrad nur teilweise ab.
- Keine Validierung im strengen Sinn: Die Muster zeigen Plausibilität, die Recovery nur, dass der
  Schätzer funktioniert.
- Keine geprüften Szenario-Werte: Notstrom, Mobilfunk, Wasser, Bargeld, Batterieradio und
  BBK-Vorsorge stützen sich auf Berichte und Umfragen, die zum Teil noch im Original zu prüfen
  sind (Annahmen-Register).
- Keine Kenntnis der Volltexte aus der Abteilung; nur „inspiriert von“.
- Kein „Panik“-Modell: Massenpanik ist in Katastrophen selten (Drury, Cocking & Reicher, 2009);
  das Modell spricht von Horten und Verdrängen. Gegenseitige Hilfe fehlt noch.
- Literatur: PMT- und PADM-Quellen, Granovetter (1978), Drury et al. (2009), Grimm et al. (ODD,
  TRACE) mit dem Hinweis „bibliografische Angaben vor Veröffentlichung prüfen“.
