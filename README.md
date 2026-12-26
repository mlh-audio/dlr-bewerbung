<p align="center"><a href="https://mlh-audio.github.io/dlr-bewerbung/"><img src="docs/bilder/vorschau.jpg" alt="Projektseite öffnen" width="900"></a></p>
<h3 align="center"><a href="https://mlh-audio.github.io/dlr-bewerbung/">▶ Zur Projektseite: Überblick in fünf Minuten, Live-Karte, Spiel im Browser</a></h3>

# Bevölkerungsverhalten bei einem mehrtägigen Stromausfall im Winter

> **Alle Verhaltensdaten in diesem Projekt sind simuliert.** Echt sind die Orte (OpenStreetMap),
> die Mobilfunkstandorte (EMF-Datenbank der Bundesnetzagentur, je 1-km-Zelle), Einwohnerverteilung
> und Haushaltsstruktur von Sankt Augustin (Zensus 2022) und die Haushaltsstichprobe des
> Mikrozensus-Campus-Files 2010, aus der die synthetische Bevölkerung gebaut ist.

Ein eigenständiges Projekt, das die Kette von der Erhebung bis zur Simulation einmal vollständig
durchläuft: Eine **Online-Befragung** und ein **Serious Game** erheben Verhalten, eine
**statistische Auswertung** macht daraus Parameter, und ein **agentenbasiertes Modell** (ABM)
spielt einen 72-stündigen Stromausfall im Januar für alle **56.060 Einwohnerinnen und Einwohner
von Sankt Augustin** durch, als synthetische Bevölkerung mit sozialem Netz. Theoretische Grundlage
ist die *Protection Motivation Theory* (PMT), eingebettet in das *Protective Action Decision Model*
(PADM).

Die Simulationsstudie fragt, **wen** mehrere Störungen zugleich treffen. Fragen, Gruppen, Maße und
Hypothesen wurden **vor** den Hauptläufen auf OSF registriert, Mindestrelevanz und Auswertungsskript
**vor dem Öffnen** der versiegelten Rohläufe
([Teil 1](https://osf.io/kb58w/), [Teil 2](https://osf.io/b6zva/), [Nachtrag 2b](https://osf.io/9xpf7/));
die Rohläufe waren bis dahin versiegelt und liegen mit Prüfsummen im Repository.

**Projektseite:** [https://mlh-audio.github.io/dlr-bewerbung/](https://mlh-audio.github.io/dlr-bewerbung/) · English version: [README_EN.md](README_EN.md)

*Mit KI-Unterstützung (Claude Code) gebaut; Fragestellung, Design und Prüfung: Marvin Hannas.*

```
 ERHEBEN                          AUSWERTEN                         MODELLIEREN                        PRÜFEN
 survey/ (SoSci, PMT + PADM) ┐                                                                          validierung/
 game/ (Serious Game)        ├─► 02_auswertung.py ─► daten/parameter.json ─► abm.py ─────────────────►  präregistrierte Designs,
   └ Teilnahmecode verknüpft ┘   CFA, Hazardmodell,     (einzige Brücke)      ▲  PADM-Kette, Netz,      Muster aus realen Ausfällen,
                                 MNL, PADM-Kette                              │  Kräfte, KRITIS         Sensitivität
 bevoelkerung/: Zensus 2022 + Campus-File ─► synthetische Bevölkerung + soziales Netz ┘
 st_augustin/: OpenStreetMap, Straßennetz, Masten ─► Karte · docs/: Projektseite mit Live-Karte
```

## Ergebnisse

Gruppen: **G1** Alleinlebende ab 75 in Privatwohnung (2.825 Personen, 5,0 %, Hauptgruppe),
**G2** Pflegebedürftige, **G3** Menschen ohne Auto, **G4** Haushalte mit Kind unter 6; „Mitte“ =
in keiner dieser Gruppen. Maße: **Y1** Anteil mit mindestens 12 h am Stück mit mindestens zwei
Mängeln, **Y2** Mangel-Personenstunden.

**Frage 1 – Verstärken sich die Störungen in der Stadt gegenseitig?** (beschreibend, nicht präregistriert;
aus denselben versiegelten Läufen von Design A)

- **Ja, rund 20 % mehr als die Summe:** Alle sechs Stressoren zusammen erhöhen Y1 um +9,3 Pp, die
  Einzeleffekte aufaddiert nur um +7,7 Pp. Gut die Hälfte des Überschusses kommt aus Kälte ×
  Wasserausfall (+0,8 Pp); der Wasserausfall allein bringt nur +0,36 Pp. Ein Teil des Überschusses
  kann am Maß liegen, das zwei Mängel zugleich verlangt.
- In Y2 ist die Verkettung dagegen leicht unteradditiv (−1,5 h), vor allem bei später Warnung ×
  Herdenverhalten (−1,3 h, über die Versorgung). Warum, wurde nicht untersucht.
- Weil die Frage erst beim Auswerten entstand, gibt es hier kein „bestätigt“; sie sollte vorab
  registriert nachgeprüft werden.

**Frage 2 – Treffen mehrere Störungen zugleich die Verletzlichen stärker?** (präregistriert; Design A: Kältewelle in 3
Stufen × späte Warnung × Herdenverhalten × schwache Nachbarschaftshilfe × Mobilfunk großflächig
× Wasserausfall × Winter-Kopplungen = 192 Zellen × 30 gepaarte Läufe = 5.760 Läufe)

| Hypothese | Maß | Compound-Überschuss G1 gegen Mitte | 98,75-%-Intervall | Mindestrelevanz | Entscheidung |
|---|---|---|---|---|---|
| H-A1 | Y1 | +0,09 Pp | [−0,58; +0,80] | 2,0 Pp | widerlegt |
| H-A2 | Y2 | +0,81 h | [+0,30; +1,34] | 4,61 h | widerlegt |

- **Kein überproportionaler Compound-Effekt** für Ältere, auch nicht für G2, G3 und G4 (Holm).
- **G1 ist trotzdem stärker belastet:** Wenn alle Stressoren zusammenkommen, sind 15,4 % von G1
  in schwerer Mehrfach-Not, in der Mitte 11,1 %. Vom Abstand (4,3 Pp) bestehen 1,8 Pp schon im
  Grundszenario, 1,9 Pp kommen von der Kälte, nicht aus einer gegenseitigen Verstärkung. G4 (Kind unter 6) liegt
  mit 8,9 % sogar unter der Mitte.
- Das soziale Netz schützt vor allem G1 (ohne Netz +7,2 Mangelstunden), vor allem über das
  Nachsehen bei Älteren. Die Raten von Hilfe und Nachsehen sind Annahmen.

**Frage 3 – Schützt die Vorsorge der anderen auch Alleinlebende ab 75?** (Modul B: Vorsorgequote
der übrigen Haushalte nach BBK-Ratgeber 0–100 % in 21 Stufen, 183 Zellen × 30 Läufe = 5.490 Läufe)

- **Bestätigt (H-B1):** Wenn 80 statt 10 % der übrigen Haushalte vorsorgen, haben Alleinlebende ab
  75, die selbst **nicht** vorsorgen, **5,4 Mangelstunden weniger** [−5,6; −5,2]
  (Mindestrelevanz 2,85 h), knapp ein Fünftel ihres Grundniveaus. Das gilt im Grundszenario; mit
  allen Stressoren sind es −2,7 h, knapp unter der Mindestrelevanz. Ebenfalls bestätigt für G3
  (ohne Auto, −3,2 h); G2 liegt darunter (−2,6 h), G4 ist unklar (−2,9 h).
- Den Schutz bringen fast nur die Vorräte (allein −5,1 h), Information allein bringt fast nichts. Etwa die
  Hälfte wirkt über die Entlastung von Läden, Ausgabestellen und Anlaufstellen (−2,7 h). Gut ein Drittel
  (−1,9 h) bleibt auch ohne die drei benannten Wege (Entlastung, Hilfe, Information) und ist nicht weiter
  aufgeschlüsselt.
- Keine Schwelle sichtbar, der Schutz wächst fast gleichmäßig; die Mindestrelevanz wird ab etwa
  55 % Vorsorge der anderen erreicht. Unter allen Stressoren ist der Schutz etwa halb so groß. Wo die Vorsorgenden wohnen, ist fast egal, und niemand wird verdrängt.

**Was folgt daraus** (unter den Modellannahmen):
1. Störungen nicht einzeln planen: Einzeln betrachtet unterschätzt man, wie viele Menschen in schwere
   Mehrfach-Not geraten; Wärme und Trinkwasser gehören in einen gemeinsamen Plan.
2. Ältere früh unterstützen: Sie sind schon ohne weitere Störung stärker belastet, die Kälte vergrößert
   den Abstand; das soziale Netz schützt deutlich.
3. Vorsorge nützt auch anderen: Vorräte entlasten Läden und Ausgabestellen und schützen so auch
   die, die selbst nicht vorsorgen können.

**Wirkungsketten und Bayes-Netz** (erkundend, nicht präregistriert; `10_bayes_netz.py`): Der Ausfall
wirkt im Modell über Ketten (Strom → Technik → Information → Verhalten → Läden, Anlaufstelle, Rettungsdienst
→ Folgen). Alle 19 Ketten wurden vor dem Hauptlauf Glied für Glied geprüft
([report/ketten_pruefung_v2.md](projekt/report/ketten_pruefung_v2.md)). Ein Bayes-Netz, gelernt aus den
5.760 versiegelten Läufen von Design A, fasst diese Ketten zusammen (26 Kanten):

- Was den Mangel treibt (Varianz der Mangel-Stunden über die 192 Zellen): Kältewelle 44 %, späte Warnung 38 %,
  Herdenverhalten 16 %; Wasser, Mobilfunk, wenig Hilfe (Budget halbiert) und Winter-Kopplungen zusammen gut 2 %,
  Zusammenspiel unter 1 %. Die Wirkungen addieren sich ungefähr. Jede wirkt auf ihrem Weg: Kälte über die Wärme,
  späte Warnung über fehlende Information (Info-Mangel 3,1 → 9,9 h, Versorgung sogar −0,4 h), Herdenverhalten über
  längere Schlangen (ohne Versorgung 16,6 → 21,7 h je Person). Die Läden sind schon im Grundszenario in jedem Lauf
  überlastet; der Anteil ≥ 12 h ohne Versorgung liegt in allen Zellen bei 27–33 %. Mehr Ladenkapazität ist nicht getestet.
- Vorhersage der Mangel-Stunden aus dem Szenario: Brier Skill Score 0,95, für ungesehene Kombinationen 0,85;
  ein nur von Hand gezeichnetes Netz erreicht 0,65.
- Rückschluss aus Lagemeldungen auf die Ursache: Herdenverhalten 0,97, späte Warnung 0,77, Mobilfunk 0,60,
  Kälte nur 0,19.
- Eine einfache logistische Regression sagt gleich gut voraus (0,96 / 0,94), passend zu „fast additiv“.
  Der Wert des Netzes liegt in den sichtbaren Wegen und im Rückschluss, nicht in besserer Vorhersage.
- Lagebild (`08_lagebild_bayes.py`): Ein stündliches Bayes-Update aus Schlangen-Meldungen grenzt nach 12 h den
  sozialen Einfluss ein; Vorhersage „mehr als die Hälfte unversorgt in 12 h“ 0,85 [0,79; 0,91]. Abdeckung der
  90-%-Intervalle 88 % (knapp unter Soll); bei falscher Ladenkapazität nur 52 %, Vorhersage noch 0,70.
- Blind bleibt das Netz für schwache Nachbarschaftshilfe und Winter-Kopplungen (keine Spur in den Lagemeldungen).
  Modul B im Netz: Mit allen Stressoren liegt G1 in 99 % der Läufe im Mittel über 44 Mangelstunden, bei 80–100 %
  Vorsorge der anderen in 7 % der Läufe (Anteil der Läufe, kein persönliches Risiko; der Mittelwert sinkt um 2,7 h).
- Die Kipppunkte (nächster Block) kommen direkt aus Modellläufen; das Netz ist ihre kompakte, prüfbare
  Zusammenfassung.

**Kipppunkte und Schwellen** (erkundend, nicht präregistriert; `13_v2_kipppunkte.py`, 20 Läufe je Stufe):
- Kein Kipppunkt: Dreht man den sozialen Einfluss vom 0- bis zum 3-Fachen, steigen die
  Mangelstunden fast linear (Stadt 16,8 → 28,5 h), ohne Sprung.
- Der Rettungsdienst hat eine Überlastschwelle (Grenze 1 h gesetzt, Wartezeit steigt fließend): Ohne Verstärkung reicht die Wartezeit ab
  4 Wagen unter 1 h (0,96 h), mit 3 Wagen sind es 4,0 h, mit 2 Wagen 7,8 h. Das Grundszenario
  (tags 4, nachts 3, ab Stunde 6 zwei zur Verstärkung) liegt über der Schwelle.
- Die Anlaufstelle hat Reserve: überlastet erst unter etwa 45 % ihrer Kapazität (alle Stressoren außer Herdenverhalten: 35 %).
- Keine volle Erholung in 72 h: Die Versorgung fällt im Tiefpunkt auf 45 % der Bevölkerung, mit allen
  Stressoren auf 26 %. Mit allen Stressoren sinkt der Anteil mit Schutz (Wärme,
  Medikamente, Notfallhilfe; geschützt = mindestens 12 °C) bis Stunde 72 auf 17 %. Erwartbar, denn der Strom kommt
  im Szenario nicht zurück.

**Validierung an realen Ausfällen** (Muster aus Köpenick 2019, Texas 2021, Spanien 2025, Münsterland 2005,
Warntag 2024; neun vorab eingefroren, M11 Berlin 2026 kam später dazu, als sein Modellwert schon bekannt war;
M1 Berlin 2025 nur Kalibrierung; nicht kalibriert): 4 Muster grün (2 davon
schwache Tests), 4 gelb, 2 rot. Rot: Abreise bei Frost zu niedrig (4,9 % statt 18 %) und Warnung
verbreitet sich zu schnell (93 % statt 50 % nach 5 h). Die Folgen gehen in
verschiedene Richtungen: Zu schnelle Warnung unterschätzt eher den Mangel an Information, zu wenige
Abreisen überschätzen eher den Mangel in der Stadt.
Die Ursache für M10 ist das soziale Netz (`14_v2_warnung.py`): Ohne Weitergabe an andere
Haushalte im selben Haus wären es 80 %, ohne alle Netz-Wege 62 % (grün). Nachgestellt wurde nichts.

**Sensitivität, Stoßtest, Hebel** (Validierungsbericht Teile 4b, 7, 8):
- Morris über 24 Annahmen, Sobol für die fünf stärksten: Unter diesen 24 hängen die Mangelstunden fast nur am
  Anteil vorsorgender Haushalte nach BBK und an der Rate der Nachbarschaftshilfe, für Ältere ab 75
  zusätzlich am Nachsehen. Nicht unter den 24: Ladenkapazität, Notstrom der Läden, sozialer Einfluss, Warnzeit.
  Das Modell ist fast additiv. **Grenze:** Gerade diese zwei Annahmen sind
  empirisch am schwächsten belegt; sie sollten zuerst mit Befragungsdaten geschärft werden.
- Stoßtest (Anlaufstelle 6 h aus, 200 Läufe): keine Hysterese, die Schlange ist 1 h danach weg.
- Hebel: Vorsorge nach BBK für alle (auch G1 selbst) spart Alleinlebenden ab 75 21,6 Mangelstunden (Mitte 15,6).
  Ohne soziales Netz haben sie 7,4 h mehr, Pflegebedürftige 4,3 h, Menschen ohne Auto 3,6 h, die Mitte 0,6 h.

Alle Zahlen: [Validierungsbericht](projekt/report/validierung.md), [Bericht, Abschnitt 10](projekt/report/report.md).
Dokumentation nach Standards: [ODD+D mit TRACE](projekt/report/odd.md),
[STRESS-ABS](projekt/report/stress.md), [CHERRIES](projekt/report/cherries.md) (geplante Befragung),
[Annahmen-Register](projekt/report/annahmen_register_v2.md).

## Starten

```bash
git clone https://github.com/mlh-audio/dlr-bewerbung.git
cd dlr-bewerbung/projekt                             # alle Projektdateien liegen in projekt/
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt  # feste Versionen (Python 3.10)
./alles_ausfuehren.sh                                # Version 2 komplett
./alles_ausfuehren.sh --schnell                      # Rauchtest mit wenigen Läufen
./alles_ausfuehren.sh --hauptlaeufe                  # zusätzlich die versiegelten Läufe neu rechnen
```

Der Gesamtlauf rechnet Version 2: Befragung und Auswertung, Bevölkerung, Auswertung von Design A
und Modul B, Knockouts, Kipppunkte und Resilienzkurve, Bayes-Netz, Muster M1–M11, Puls-Test,
Morris und Sobol, Power, Karte. Design A und Modul B wertet er aus den eingecheckten, versiegelten
Rohläufen aus; die Auswertungsskripte prüfen vorher deren Prüfsummen. Mit `--hauptlaeufe` rechnet
er diese Läufe zusätzlich neu (mehrere Stunden) und vergleicht sie Bit für Bit mit dem Siegel. Bitgleich sind die Läufe nur auf
derselben Rechnerart (gerechnet auf macOS arm64); auf Linux weichen sie geringfügig ab, die
Mangelstunden um etwa 0,1 h.
Am Ende schreibt er `ergebnisse/lauf_manifest.json` (Commit, Paketversionen, Bevölkerungs- und
Mastquelle, Laufzeit; das eingecheckte Manifest stammt noch von einem Schnelllauf vom 18.12.2026 mit
Version 1) und prüft mit `report/skripte/website_zahlen.py`, ob die Projektseite
dieselben Zahlen zeigt.

**Campus-File oder Ersatz-Seed.** Das Mikrozensus-Campus-File 2010 darf nicht weitergegeben werden
und liegt deshalb nicht im Repository. Wer es selbst herunterlädt (Forschungsdatenzentren der
Statistischen Ämter) und nach `bevoelkerung/rohdaten/campusfile/` legt, bekommt die
Standard-Bevölkerung. Ohne die Datei baut der Gesamtlauf einen **Ersatz-Seed** und sagt das am
Anfang und am Ende deutlich; die Gruppen sind damit anders zusammengesetzt, Nachrechnungen prüfen
dann nur die Logik.

| Zum Anschauen | Wie |
|---|---|
| Projektseite mit Live-Karte aller 192 Szenarien und Spiel im Browser | [https://mlh-audio.github.io/dlr-bewerbung/](https://mlh-audio.github.io/dlr-bewerbung/) oder `docs/index.html` per Doppelklick |
| Serious Game (Desktop) | `.venv/bin/python game/spiel.py` |
| Abbildungen der Studie | `projekt/report/bilder/`, `projekt/validierung/designA/`, `projekt/validierung/modulB/` |

## Theoretischer Rahmen: PADM mit eingebetteter PMT

Zwei Theorien teilen sich die Arbeit:

- Das **Protective Action Decision Model** (PADM; Lindell & Perry, 2012) beschreibt den **Weg einer
  Information**: Hinweisreize und Warnungen → empfangen, beachten, verstehen → Wahrnehmung von
  Bedrohung, Schutzmaßnahmen und Akteuren → Informationssuche → Entscheidung → Verhalten, beeinflusst
  von situativen Förderern und Hindernissen.
- Die **Protection Motivation Theory** (PMT; Rogers, 1975; 1983) liefert die **Bewertung** in der
  Mitte: Bedrohungseinschätzung (Schwere + Verwundbarkeit − Vorteile des Nichtstuns) und
  Bewältigungseinschätzung (Wirksamkeit + Selbstwirksamkeit − Kosten der Maßnahme) → adaptive oder
  maladaptive Reaktion.

![PADM-Kette mit eingebetteter PMT-Bewertung](projekt/report/bilder/pmt_padm_kette.png)

Jedes Konstrukt ist im Fragebogen, in den Daten, in der Auswertung und im Modell nachvollziehbar.
Die vollständige Tabelle Konstrukt → Theorie → Item → Variable → Parameter steht im
[Bericht, Abschnitt 1.2](projekt/report/report.md#12-vom-konstrukt-zum-modellparameter); hier die Kurzform:

| Konstrukt | Theorie | Frage | Variable | Modellparameter |
|---|---|---|---|---|
| Schwere, Verwundbarkeit, Belohnungen des Nichtstuns | PMT, Bedrohung | SW01, VU01, BE01 | `schwere`, `verwund`, `belohn` → `bedrohung` | `handeln.bedrohung`, `reaktion.*.bedrohung` |
| Wirksamkeit, Selbstwirksamkeit, Kosten | PMT, Bewältigung | RE01, SE01, RC01 | `wirks`, `selbstw`, `kosten` → `bewaeltigung` | `handeln.bewaeltigung`, `reaktion.*.bewaeltigung`, `kampagne_bewaeltigung` |
| Furcht | PMT, Mediator (optional) | FU01 | `furcht_c` | `handeln.furcht_c`, `reaktion.*.furcht_c` |
| Reaktion adaptiv / informieren / abwarten / maladaptiv | PMT und PADM | RK01–03 | `reaktion`, `reaktion_detail` | `reaktion.*`, `reaktion_detail.horten`, `handeln.reaktion_*` (Zustand wirkt auf die Rate) |
| Hinweisreize: Dauer, Umwelt, Nachbarn, Quelle der Warnung | PADM | Vignettenfaktoren | `stunde`, `umwelt`, `nachbarn`, `warnkanal` | `handeln.log_stunde`, `.umwelt`, `.nachbarn`, `.warnkanal_*` |
| Empfang über Warnkanäle | PADM | WK01 | `kanal_app` … `kanal_social` | `padm.empfang.*` |
| Beachten, Verstehen | PADM | BA01, VS01 | `beachten`, `verstehen` | `padm.beachten.*`, `padm.verstehen.*`, `handeln.warnung_x_beachten` |
| Wahrnehmung der Akteure (Vertrauen, Expertise, Schutzverantwortung) | PADM | AK01 | `vertrauen_behoerden_c`, `vertrauen_hilfsorg_c`, `vertrauen_medien_c`, `verantwortung_behoerden_c` | `handeln.vertrauen_behoerden_c`, `padm.beachten/verstehen.*`, `aktion.*.vertrauen_hilfsorg_c`, `reaktion.*.vertrauen_medien_c`, `reaktion.*.verantwortung_behoerden_c`, `vertrauen_verschiebung` |
| Informationssuche und -quellen | PADM | IS01, IQ01 | `info_suche_c`, `info_*` | `reaktion.informieren.info_suche_c`, `padm.info_quelle.*` |
| Förderer und Hindernisse | PADM | MA04, MA09–MA11, MB07 | `auto`, `bus`, `mobil_eingeschraenkt`, `pflege`, `strom_geraet` | `aktion.*.auto`, `verfuegbarkeit` (tanken nur mit Auto), `handeln.mobil_eingeschraenkt`, `.pflege`, `.strom_geraet` |

**Grenze:** Beide Theorien sagen Absichten besser vorher als tatsächliches Verhalten. **Genau deshalb
Survey + Serious Game:** Die Vignetten messen Absichten, das Spiel Entscheidungen, und das Modell
schätzt die Lücke als eigenen Parameter. Weitere Grenzen (additive Indizes, PADM als Rahmen- statt
Rechenmodell, kurze Skalen, Hazardmodell nur für das erste Losgehen) im Bericht, Abschnitt 1.3.

## Erheben

**Online-Befragung (`survey/`).** Der Fragebogen ist als Projekt in SoSci Survey angelegt
(Projekt-ID 573432; Import-Datei `survey/sosci_projekt.xml`, Abgleich über die SoSci-API mit
`survey/sosci_hochladen.py pruefen`). Die Druckansicht aus SoSci liegt als [survey/fragebogen_sosci.pdf](projekt/survey/fragebogen_sosci.pdf). `survey/fragebogen.md` wird bei jedem Gesamtlauf aus derselben
Quelle erzeugt wie das XML, damit beide wortgleich bleiben. Er erhebt Merkmale (Alter, Kinder, Auto,
Bus, Mobilität, Pflege, Vorräte, Erfahrung, Medikamente, medizinische Geräte, Heizung ohne Strom),
die sechs PMT-Konstrukte und Furcht mit je drei Items, die PADM-Blöcke (Warnkanäle, Beachten,
Verstehen, Vertrauen in Behörden, Feuerwehr/THW und Medien, Informationssuche) und dann faktorielle
Vignetten:

> „An einem Werktag im Januar fällt um 7 Uhr morgens in Ihrer ganzen Region der Strom aus. …
> *[Draußen ist es dunkel, weil die Straßenbeleuchtung aus ist. Die Tankstelle an der Ecke hat
> geschlossen … / Geschäfte … haben teilweise geöffnet.]* *[Es gibt bisher keine offizielle Warnung /
> Auf Ihrem Handy erscheint eine offizielle Warnmeldung … / Die Sirenen heulen … / Ein Nachbar
> erzählt Ihnen …]* *[Etwa ein Viertel Ihrer Nachbarn ist schon losgegangen …]*“
> Dann für fünf Zeiträume (0–3, 3–12, 12–24, 24–48, 48–72 h): „Würden Sie **in diesem Zeitraum**
> Ihre Wohnung verlassen? Wenn ja, wohin zuerst?“ Am Ende: „Welche Aussage beschreibt am besten,
> wie Sie in dieser Situation insgesamt reagieren würden?“ (gezielt das Nötige tun, erst
> Informationen suchen, abwarten, so viel wie möglich besorgen, nicht daran denken)

Jede Person bekommt drei von 32 Vignettentypen (Quelle der Warnung × Umweltreiz × Nachbarn). Weil
die Faktoren zufällig kombiniert werden, kann man ihre Effekte trennen. Ein zweiter Vignettenblock
variiert *Handynetz ja/nein × Kältewelle ja/nein* und soll die Annahmen für Compound Events durch
Daten ersetzen. Das Codebook ordnet jede Frage einem Modellparameter zu.

**Herkunft und Prüfung der Fragen.** Für PMT und PADM bei einem Stromausfall gibt es keine
Standardskala. Die Fragen zu diesen Konstrukten sind deshalb, wie in diesem Forschungsfeld üblich,
eigens formuliert und eng an die Konstrukte der Theorien angelehnt. Übernommen oder angelehnt sind
etablierte Bausteine: die Kurzskalen OSSS-3 (soziale Unterstützung) und LSNS-6 (soziales Netz) in
Arbeitsübersetzung, die Vorsorgeliste nach der BBK-Checkliste, die Demografie nach den
Demographischen Standards sowie Ernsthaftigkeits- und Aufmerksamkeitsprüfung. Testtheoretisch
geprüft ist das Messmodell: CFA (ML-Schätzung), Reliabilität (ω), metrische Messinvarianz über zwei
Altersgruppen (angenähert) und Parameter Recovery. Die ordinale CFA (WLSMV) ist als R-Skript
vorbereitet und noch nicht gerechnet ([Methodik](projekt/survey/methodik_grundlagen.md),
[Messmodell](projekt/survey/messmodell_plan.md)). Diese Prüfungen laufen auf simulierten Antworten
und zeigen, dass Aufbau und Auswertung funktionieren. Ob die Fragen bei echten Befragten messen,
was sie messen sollen, klärt der Pretest (kognitive Interviews, Item-Pretest mit 100–150 Personen).

**Serious Game (`game/`).** Man erlebt den Stromausfall Stunde für Stunde und entscheidet jede
Runde: abwarten, einkaufen, tanken, Apotheke/Arzt, Anlaufstelle oder Gebiet verlassen.
Warnzeitpunkt, Tempo der Nachbarn und eine Kältewelle ab Stunde 36 (bei der Hälfte der Personen,
per Radiomeldung „strenger Frost bis −12 °C“, die Wohnung kühlt doppelt so schnell aus) werden pro
Person zufällig gesetzt. Die Fragen im Spiel sind eigens formuliert und noch nicht an echten Spielenden geprüft.

**Survey und Spiel über den Teilnahmecode verknüpft.** SoSci zeigt am Ende einen Code aus 6
Zeichen mit Prüfziffer (z. B. `K7M2Q7`; jeder einzelne Tippfehler fällt auf, `game/teilnahmecode.py`).
Im Spiel gibt man ihn ein; das Spiel schreibt den Code zu jeder Sitzung. `survey/export_sosci.py`
bringt den SoSci-Export ins Format von `daten/personen.csv` (mit Spalte `teilnahmecode`, Person-IDs
ab 1.000.000), und `02_auswertung.py --spiel-logs` führt beides über den Code zusammen. So stehen für
die Spieldaten alle Merkmale aus dem Survey zur Verfügung, ohne dass das Spiel sie noch einmal
abfragt. Doppelte oder ungültige Codes werden nicht zugeordnet, fehlende Werte gemeldet. Echte
Antworten und Logs stehen in `.gitignore`. (Vorsicht: `--spiel-logs` überschreibt
`daten/parameter.json`.)

**Simulierte Daten (`01_survey_simulieren.py`).** Solange es keine echten Daten gibt, erzeugt
dieses Skript 800 Befragte aus festgelegten „wahren“ Parametern, mit begründeten Korrelationen
zwischen den Konstrukten (z. B. Vertrauen in Behörden und Beachten von Warnungen). Die Effekte
liegen auf latenten Konstrukten, die Items kommen aus einem Faktormodell; absichtlich eingebaut sind
Störungen, die das Schätzmodell nicht kennt (Zustimmungstendenz, ein Methodenfaktor, Streuung je
Person und Vignette). Im Spiel handeln die simulierten Personen früher, als sie im Fragebogen
angeben: die **Lücke zwischen Absicht und Verhalten**.

## Auswerten (`02_auswertung.py`)

1. **Messmodell:** konfirmatorische Faktorenanalyse aller 13 Skalen mit mehreren Items (`semopy`):
   CFI 1,000, RMSEA 0,003, SRMR 0,023; Omega 0,68–0,83; HTMT höchstens 0,65; metrische Invarianz
   nach Alter (unter 60 / ab 60) in einer Näherung ohne Auffälligkeit. Die gute Passung ist erwartbar, weil die Daten aus einem Faktormodell stammen.
   Aus den Faktorwerten die PMT-Indizes `bedrohung = Schwere + Verwundbarkeit − Belohnung` und
   `bewaeltigung = Wirksamkeit + Selbstwirksamkeit − Kosten`, eine gängige Vereinfachung.
2. **Wann geht jemand los?** Ein diskretes Hazardmodell mit cloglog-Link und Random Intercept
   (in R grob `glmer(..., family = binomial("cloglog"), offset(log(intervall_h)))`):
   `handeln ~ log_stunde + nachbarn + warnkanal + warnung:beachten + umwelt + bedrohung * bewaeltigung + furcht + vertrauen + reaktion + vorrat + kinder + mobil_eingeschraenkt + pflege + strom_geraet + slot + game + (1 | person)`
   - `exp(xβ + u)` ist eine **Rate pro Stunde**, die das ABM direkt nutzt; die Länge der
     Zeiträume in der Vignette geht exakt ein.
   - Die **SD des Random Intercepts** sagt, wie unterschiedlich Menschen ticken.
   - Der Koeffizient von **game** misst den **Format-Effekt** (Spiel gegen Fragebogen); das Modell rechnet mit dem Spiel-Niveau. Ohne Random Intercept würde er fast verschwinden, weil schnelle Spieler früh aus dem Log ausscheiden (Selektionseffekt).
   - `slot` fängt Reihenfolge-Effekte der Vignetten ab, `reaktion` ist die Gesamtreaktion.
3. **Wohin?** Multinomiales Logit über fünf Ziele: einkaufen, tanken (nur mit Auto), Apotheke/Arzt,
   Anlaufstelle (Notruf, Hilfe, Wärme) und Gebiet verlassen, mit Vertrauen in Hilfsorganisationen
   und Handlungskosten; Standardfehler nach Person geclustert.
4. **Wie insgesamt?** Multinomiales Logit über die Reaktion (adaptiv, informieren, abwarten,
   maladaptiv) mit Bedrohung, Bewältigung, ihrer Interaktion, Furcht, Vertrauen in Behörden und
   Medien, Schutzverantwortung und Infosuche; Standardfehler nach Person geclustert.
5. **PADM-Kette:** Anteile der Warnkanäle und Informationsquellen, Beachten und Verstehen in
   Abhängigkeit vom Vertrauen in Behörden.
6. **Parameter Recovery:** 94 von 101 wahren Werten liegen im 95-%-Intervall (93 %), trotz der
   eingebauten Störungen (`ergebnisse/16_parameter_recovery.png`); Hazard 26 von 26, Ziel 35 von 35,
   Reaktion 30 von 36, PADM 3 von 4. Die Abweichungen sitzen fast alle im Reaktions-Logit. Das ist
   eine **Verifikation** des Schätzers, keine **Validierung** des Modells.

Ergebnis: `daten/parameter.json`, die einzige Verbindung zwischen Statistik und Modell.

## Modellieren (`abm.py`)

Die vollständige Beschreibung nach ODD+D mit TRACE steht in [report/odd.md](projekt/report/odd.md). Kurzfassung:

- **Synthetische Bevölkerung** (`bevoelkerung/`): 56.060 Personen in rund 27.800 Haushalten auf
  1.254 bewohnten 100-m-Zellen, aus Haushalten des Mikrozensus-Campus-Files 2010 per Iterative
  Proportional Updating (IPU) auf die Zensus-2022-Tabellen der Stadt gewichtet, in 20 Replikaten;
  Pflegebedarf nach der Pflegestatistik 2025. Einstellungen (PMT, Vertrauen, Warnkanäle, Vorräte)
  kommen per Hot-Deck von simulierten Befragten.
- **Soziales Netz:** Hausgemeinschaft und Nachbarschaft, Familie, Bekannte, Pflegedienste und
  digitale Gruppen. Herdenverhalten als komplexe Ansteckung (erst ab zwei Kontakten),
  Nachbarschaftshilfe mit Budget, Nachsehen bei Alleinlebenden ab 75, Pflegedienst mit Triage.
- **Kräfte und KRITIS:** Rettungsdienst als Pool aus RTW mit Fahrzeiten zu Kliniken außerhalb,
  Feuerwehr als gemeinsamer Personalpool mit Vorrang, Kinderklinik, Dialyse, vier Pflegeheime
  ohne eigenen Notstrom, KAT-Leuchttürme als Anlaufstellen.
- **Infrastruktur:** 22 Mobilfunkmasten aus der EMF-Datenbank je 1-km-Zelle mit Redundanz,
  Notstrom und Diesel in Läden, Tankstellen und Apotheken, Bargeld, Leitungswasser.
  Winter-Kopplungen (Schalter): Akkus und Mast-Batterien schwächer bei Frost, mehr Notfälle,
  Leitungen frieren ein.
- **Ablauf je Stunde:** Auskühlung und Verbrauch → Hinweisreize → Empfang der Warnung über
  funktionierende Kanäle → Beachten und Verstehen → PMT-Bewertung und Reaktion → Losgehen
  (geschätztes Hazardmodell) → Ziel (geschätztes multinomiales Logit) → Bedienung bis Kapazität
  und Lager → Hilfe im Netz → Abreise des Haushalts.
- **Lage aus `daten/szenario.json`**, gemeinsam für Modell, Spiel, Survey-Texte und Karte; jeder
  Wert mit Begründung und Quelle. Grundszenario: 72 h Stromausfall an einem Januartag, offizielle
  Warnung nach 3 h. Kalibriert ist nur die Nutzung der Leuchttürme (Berlin 2025).

Die Gewichte von Hazard, Ziel- und Reaktionswahl und der PADM-Kette sind **geschätzt** (aus
simulierten Daten). Alles andere sind **gesetzte Annahmen** mit Quelle und Spanne im
[Annahmen-Register](projekt/report/annahmen_register_v2.md).

## Was wo liegt

Alle Pfade beziehen sich auf den Ordner [`projekt/`](projekt/); die Projektseite liegt in [`docs/`](docs/).

| Ordner / Datei | Inhalt |
|---|---|
| `survey/` | Fragebogen für SoSci Survey (Projekt 573432): PMT- und PADM-Skalen, faktorielle Vignetten, Modul soziales Netz und Hilfe; Codebook, Generator, XML, Druckansicht als PDF, Messmodell |
| `game/` | Serious Game „72 Stunden ohne Strom“ mit Teilnahmecode; die Browser-Fassung liegt in `docs/spiel/` |
| `01_survey_simulieren.py`, `02_auswertung.py`, `skalen.py`, `hazard_modell.py` | simulierte Befragte und Spiel-Logs; CFA, Omega, Messinvarianz, Hazardmodell, Ziel- und Reaktions-Logit, PADM-Kette, Parameter Recovery |
| `bevoelkerung/` | synthetische Bevölkerung: Zensus holen, Seed, IPU, Validierung gegen den Zensus, Pflegebedarf, soziales Netz, Masten |
| `abm.py` | das Modell |
| `03_` bis `15_…py` | Begleitanalysen: Power-Analyse für die echte Studie, Bayes-Netz, Gruppenvergleich, Knockouts (`12_`), Kipppunkte und Resilienzkurve (`13_`), Warnkette (`14_`), Gegenrechnung Haushaltseinkauf (`15_`); `03_`, `05_`, `07_`–`09_` sind Analysen von Version 1 (`--mit-v1`) |
| `validierung/` | Präregistrierungen (Markdown, PDF, Prüfsummen), Vorprüfung, Hauptlauf Design A, Modul B, Auswertung, Muster-Validierung, Sensitivität; versiegelte Rohläufe (`*.csv.gz`) |
| `st_augustin/` | Geodaten (OpenStreetMap, Straßennetz, KRITIS), räumliche Simulation, Karte, Web-Export der Live-Karte |
| `daten/` | `szenario.json` (alle Annahmen mit Quelle), `parameter.json` (geschätzte Gewichte), simulierte Befragungs- und Spieldaten |
| `ergebnisse/` | Tabellen und Abbildungen der Begleitanalysen, Lauf-Manifest |
| `report/` | Bericht, ODD+D mit TRACE, STRESS-ABS, CHERRIES, Validierungsbericht, Annahmen-Register, Hintergrundpapiere, interne Prüfberichte |
| `web/` | ältere Browser-Demo von Modell Version 1 (vereinfachtes Gitter); die Ergebnisse oben stammen aus Version 2 |
| `kontext/` | Empirie zu realen Stromausfällen, Mobilfunkstandorte je 1-km-Zelle |
| `tests/` | Gleichheitstest des Modells |

## Grenzen

- **Alle Verhaltensdaten sind simuliert.** Die Validierung zeigt Plausibilität, nicht Richtigkeit.
- Alle Aussagen gelten **unter den Modellannahmen.** Gruppen unterscheiden sich nur über benannte
  Mechanismen (Auskühlung, Auto, Radio, Netz, Mobilität, Pflege). Ein fehlender Compound-Effekt
  kann auch heißen, dass ein realer Verstärkungsweg im Modell fehlt.
- PMT und PADM sagen Absichten besser vorher als Verhalten; auch das Spiel ist kein echtes
  Verhalten. Fragebogen und Spiel sind testtheoretisch bisher nur an simulierten Daten geprüft;
  die empirische Prüfung (Pretest, echte Erhebung) steht noch aus.
- Die Informationskette ist zu schnell, die Abreise bei Frost zu niedrig (Muster M10, M3 rot).
- Ein Einkauf versorgt nur die Person, die einkauft, nicht den Haushalt. Eine Gegenrechnung mit
  geteilten Einkäufen (`15_v2_haushaltsvorrat.py`, 30 Läufe, erkundend) senkt die schwere
  Mehrfach-Not mit allen Störungen in der Stadt von 11,3 auf 8,6 %, bei Alleinlebenden ab 75 nur
  von 15,5 auf 14,9 %. Das Modell überschätzt den Mangel in Mehrpersonenhaushalten also eher.
- Raten von Nachbarschaftshilfe, Nachsehen und Isolation sind Annahmen; Leitungsfrost ist eine
  Obergrenze; der Herdenschutz hängt an der Annahme, dass Vorsorgende Läden und Ausgabestellen
  entlasten.
- Der Rettungsdienst wird in Design A nie knapp. Horizont 72 h (Berlin 2026 dauerte rund 104 h).
  Tod und bleibende Schäden sind nicht modelliert.
- Bevölkerung: Seed von 2010, Einstellungen per Hot-Deck, nur Wohnbevölkerung, keine Pendler. Die
  Hauptergebnisse gelten nur mit dem Campus-File-Seed.
- Geplant, noch nicht gerechnet: Design C (Scenario Discovery) und die Sensitivität für den Anteil
  isolierter Haushalte.

## Quellen

- Theorie: Rogers (1975; 1983) und Floyd,
  Prentice-Dunn & Rogers (2000) zur Protection Motivation Theory; Lindell & Perry (2012) zum
  Protective Action Decision Model; Granovetter (1978) zu Schwellenmodellen; Drury, Cocking &
  Reicher (2009) zu Solidarität in Notlagen. Vollständige Angaben im Bericht.
- Methoden: Grimm et al. (2020), Müller et al. (2013) und Grimm et al. (2014) zu ODD,
  ODD+D und TRACE; Morris (1991); Saltelli et al. (2010); Scheffer et al. (2009); Huff (1963/1964);
  Wood (2010).
- Szenario-Werte (Details und Prüfstatus in `daten/szenario.json`): TAB-Bericht Petermann et al.
  (2011), BT-Drs. 17/5672; BBK-Ratgeber; Berichte und Expertenkommission zum Berliner Stromausfall
  im Januar 2026; Berlin-Treptow-Köpenick 2025; NeuENV 2013 nach BT-Drs. 20/3009; YouGov/dpa 2026.
- Verwandte Arbeiten am DLR (nur nach Kurzbeschreibungen und Abstracts, deshalb „inspiriert von“):
  DLR-Projekt PreKris; Lichte, Sill Torres & Engler (2022), *Infrastructures* 7(5);
  Halekotte, Mentges & Lichte (2024); Schneider, Halekotte, Comes, Lichte & Fiedrich (2025), ERIMap.
- Daten: © OpenStreetMap-Mitwirkende (ODbL 1.0); Statistisches Bundesamt, Zensus 2022;
  Mikrozensus 2010 Campus-File (FDZ der Statistischen Ämter; Mikrodaten und Replikate werden nicht
  veröffentlicht).
