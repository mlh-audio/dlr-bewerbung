# Plan Version 2: Verhaltensprofile, heterogene Parameter und soziales Netzwerk

**Stand:** 17.12.2026, 22:15 Uhr · **Status:** Plan, kein Code geändert · **Freigabe:** offen (Marvin)
**Grundlage gelesen:** `abm.py`, `skalen.py`, `01_survey_simulieren.py`, `02_auswertung.py`, `bevoelkerung/README.md`, `bevoelkerung/bevoelkerung.py`, `bevoelkerung/merkmale.py`, `survey/variablen_pmt_padm.md`, `daten/szenario.json`, `daten/parameter.json`, `report/annahmen_register.md`, `kontext/empirie_stromausfaelle.md`, `validierung/muster.json`, `alles_ausfuehren.sh`.

**Alle Daten des Projekts sind simuliert.** Version 2 ändert daran nichts. Sie macht das Modell bereit für echte Befragungsdaten: Kommen echte SoSci-Daten, tauscht man nur die Eingabe aus.

Literaturangaben stehen in Abschnitt 9. Sie sind echte Werke, aber nicht alle wurden für diesen Plan im Volltext gelesen. Was als **„zu prüfen“** markiert ist, muss vor einer Veröffentlichung nachgeschlagen werden. Zahlen ohne Quelle sind **Annahmen** und als solche gekennzeichnet.

---

## 0. Kurzfassung

| Baustein | Was neu ist | Wo | Größtes Risiko |
|---|---|---|---|
| **1 Profile (LPA)** | 3–5 latente Verhaltensprofile aus den PMT/PADM-Skalen; ein Klassifikationsmodell ordnet jeder der 56.060 Personen ein Profil zu | neu `02b_profile.py`, Zuweisung in `bevoelkerung/profile_zuweisen.py` | In den simulierten Daten gibt es **keine echten Profile** (alle Konstrukte sind normalverteilt). Eine LPA würde Scheinklassen finden. Darum braucht `01` eine Option mit wahren Profilen und einen Nulltest. |
| **2 Heterogene Parameter** | Hazardmodell mit zufälligen Steigungen und profilabhängigen Mittelwerten (hierarchisch-bayesianisch); jeder Agent zieht eigene Gewichte | neu `02c_hierarchisch.py`, `abm.py` liest sie | Drei Vignetten je Person identifizieren zufällige Steigungen nur schwach. Recovery muss zeigen, welche Streuungen schätzbar sind. |
| **3 Netzwerk** | Haushaltsnetz mit drei Schichten (Nachbarschaft, Familie, Bekannte). Herdeneffekt, Warnung, Gerüchte und Nachbarschaftshilfe laufen über Kanten | neu `bevoelkerung/netzwerk.py`, `abm.py` | Kaum Daten zu Netzgröße und Hilfeverhalten in Deutschland. Die Hilfe-Parameter sind gesetzt und werden nur über Sensitivität abgesichert. |

**Grundsatz für den Umbau:** Alles Neue bekommt einen Schalter in `STANDARD_SZENARIO` mit dem Standard „aus“. Dann rechnet `abm.py` mit alten Einstellungen **bitgenau wie Version 1**. Ein Test in `bevoelkerung/pruefen.py` sichert das ab. So bleiben die Ergebnisse von Version 1 jederzeit nachrechenbar.

**Aufwand:** etwa 9–13 Stunden Bauzeit in parallelen Threads plus 2–3 Stunden für die Neuläufe. Das ist gut ein Arbeitstag (Abschnitt 8).

---

## 1. Ausgangslage: was Version 1 schon kann und wo sie aufhört

**Heterogenität heute.** Jeder Agent hat eigene PMT-Werte, Vertrauen, Kanäle und Vorräte. Er bekommt sie per Hot-Deck von einem simulierten Befragten gleicher Altersklasse, gleichen Kinder- und Autostatus (`merkmale.py`, Schritt 3). Dazu kommt ein zufälliger Achsenabschnitt `u ~ N(0, sd_person)` (`erzeuge_bevoelkerung`). Die **Koeffizienten** (`param["handeln"]`, `param["reaktion"]`) sind aber für alle gleich. Zwei Agenten mit gleichen Skalenwerten reagieren auf Nachbarn, Warnung und Umweltreiz also genau gleich stark.

**Soziale Einbettung heute.** `raum["nachbarn"]` enthält die 8 räumlich nächsten Personen außerhalb des eigenen Haushalts (KD-Baum). Dabei fällt auf: **Alle Personen einer 100-m-Zelle haben dieselbe Koordinate** (Zellmittelpunkt, geprüft an Replikat 1). Die „8 nächsten“ sind darum innerhalb der Zelle nur durch die Reihenfolge des KD-Baums bestimmt, also faktisch zufällig. Es gibt keine Familie oder Bekannten. Hilfe unter Nachbarn kommt im Modell nicht vor. Der Herdeneffekt (`handeln.nachbarn` = 2,52 auf der cloglog-Skala) ist laut Annahmen-Register die größte Verhaltensunsicherheit („Größe unbelegt; zentrale Stellgröße“).

**Was die Empirie dazu sagt** (aus `kontext/empirie_stromausfaelle.md`): Rubin & Rogers (2019) finden in 47 Studien kaum Panik, Altruismus überwiegt. In Spanien 2025 bewerteten 88 % das Verhalten ihrer Nachbarn als gut oder sehr gut (CIS 3513). Ältere und Menschen mit Vorerkrankung brauchen gezielte Hilfe. Für das Modell heißt das: **Soziale Kontakte sollten nicht nur Nachfrage treiben (Herde), sondern auch Lücken schließen (Hilfe).** Genau das kann Version 1 nicht abbilden.

**Zahl, die neugierig macht:** In Replikat 1 gibt es **3.349 Einpersonenhaushalte ab 75 Jahren**. Ob diese Gruppe die Versorgungslücke trägt, hängt fast vollständig davon ab, ob sie jemand erreicht. Diese Frage kann erst Version 2 beantworten.

---

## 2. Baustein 1: Latente Profile (LPA)

### 2.1 Ziel

Aus den Skalen der Befragung werden wenige Typen geschätzt, zum Beispiel „Vorsorgende“, „Abwartende“, „Ängstliche“ und „Hilfesuchende“. Die Namen stehen erst nach der Schätzung fest und werden nicht vorab gesetzt. Jeder Agent bekommt ein Profil. Das Profil verschiebt seine Entscheidungsgewichte (Baustein 2).

### 2.2 Indikatoren

Standardisierte **Faktorwerte** aus `skalen.py` (Regressionsfaktorwerte, schon messfehlerkorrigiert), damit Messfehler nicht als Profilunterschied erscheint:

- PMT: `schwere`, `verwund`, `belohn`, `wirks`, `selbstw`, `kosten`, `furcht`
- PADM: `vertrauen_behoerden`, `beachten`, `info_suche`
- Vorsorge als Verhalten: `bbk_index` (formativer Index, deshalb **nur als Kovariate oder Validierungsgröße**, nicht als Indikator, siehe 2.6)

Zehn stetige Indikatoren bei n = 800 sind machbar. Nylund, Asparouhov & Muthén (2007) zeigen in Simulationen, dass BIC und Bootstrap-LRT ab einigen hundert Fällen die Klassenzahl meist richtig finden, wenn die Klassen gut getrennt sind. Bei schwach getrennten Klassen reicht n = 800 womöglich nicht. Das prüft die Power-Rechnung in 2.5.

### 2.3 Schätzung

- **Modell:** Gaußsches Mischmodell (`sklearn.mixture.GaussianMixture`, schon installiert über scikit-learn, das pgmpy mitbringt). Verglichen werden K = 1…6 und zwei Kovarianzformen: diagonal (klassische LPA) und voll.
- **Wahl von K:** BIC als Hauptkriterium, dazu Entropie (≥ 0,7 wünschenswert, zu prüfen), kleinste Klasse ≥ 5 %, Stabilität über 50 Startwerte und Bootstrap-Stichproben (bereinigter Rand-Index). Ein Bootstrap-LRT wie in Mplus fehlt in sklearn. Wir können ihn selbst als parametrischen Bootstrap bauen, das kostet etwa eine Stunde Rechenzeit (optional).
- **Bekannte Falle:** Mischmodelle finden bei schiefen oder nicht normalen Daten Klassen, die es nicht gibt (Bauer & Curran 2003). Unsere Likert-Skalen sind gerundet und begrenzt. Darum ist der **Nulltest in 2.5** Pflicht.
- **Ausgabe:** `daten/profile.json` mit K, Anteilen, Mittelwerten je Profil (in z-Werten und auf 1–5), Entropie, Gütemaßen. Eine Abbildung `ergebnisse/23_profile.png` (Profilplot mit Konfidenzbändern).

### 2.4 Zuordnung auf die synthetische Bevölkerung

Die Agenten haben keine Fragebogenantworten. Ihr Profil muss aus Merkmalen kommen, die **sowohl die Befragung als auch die Bevölkerung** kennen.

**Gemeinsame Merkmale heute:** `alter`, `kinder`, `auto`, `haushalt` (Haushaltsgröße), `medikamente`, `mobil_eingeschraenkt`, `pflege`, `strom_geraet`, `erfahrung` (in der Bevölkerung nur über den Spender).

**Lücken, die vorher zu schließen sind:**

| Merkmal | Fragebogen | `01` simuliert es? | Bevölkerung hat es? | Vorschlag |
|---|---|---|---|---|
| Geschlecht | MA05 | **nein** | ja (`geschlecht`) | `01` um `geschlecht` ergänzen (Methodik-/C-Thread) |
| Bildung | MA06 (Destatis-Kategorien) | **nein** | nein, aber im Campus-File vorhanden | in `01` ergänzen; in `02_seed_campusfile.py` die Bildungsvariable des Campus-Files mitnehmen (Variablenname im Schlüsselverzeichnis prüfen) |
| Familienstand / allein lebend | nicht erfragt | nein | ja (`familienstand`, `hh_typ`) | allein lebend aus `haushalt = 1` ableiten, kein neues Item nötig |
| Wohneigentum, Baujahr | MA08 Gebäude | nein | ja (Zensus-Zelle) | optional, eher schwach |

**Verfahren (dreistufig, nach Vermunt 2010 bzw. Asparouhov & Muthén 2014):**

1. LPA ohne Kovariaten schätzen (Profile bleiben dadurch unabhängig von der Soziodemografie definiert).
2. Für jede befragte Person die Profilwahrscheinlichkeiten speichern.
3. Ein multinomiales Logit sagt das Profil aus den gemeinsamen Merkmalen vorher. Damit die Unschärfe der Zuordnung nicht verloren geht, wird es mit den Wahrscheinlichkeiten aus Schritt 2 gewichtet (Pseudo-Klassen bzw. BCH-Gewichte; vereinfachte Umsetzung, im Code dokumentieren).

**Zuweisung je Agent:** Das Profil wird aus den vorhergesagten Wahrscheinlichkeiten **gezogen**, nicht als häufigstes Profil gesetzt. Sonst verschwinden kleine Profile, weil sie selten die höchste Wahrscheinlichkeit haben. Danach wird der **Hot-Deck-Spender innerhalb des Profils** gezogen (gewichtet mit der Profilwahrscheinlichkeit des Spenders) statt wie bisher nur nach Altersklasse × Kinder × Auto. So bleiben die Zusammenhänge zwischen allen Fragebogenmerkmalen erhalten. Kinder übernehmen wie bisher das Profil ihrer Haushaltsvertretung.

**Ehrliche Erwartung:** In `01` hängen die latenten Konstrukte nur schwach an der Soziodemografie (z. B. Schwere +0,4 ab 65 Jahren bei einer Streuung von 0,7). Die Vorhersage des Profils aus Alter und Haushalt wird darum unscharf sein. In echten Daten ist das vermutlich ähnlich. Das ist kein Fehler, sondern ein Befund, den der Plan sichtbar machen soll: Die Klassifikationsgüte (Trefferquote gegen Zufall, McFadden-R²) gehört in den Report. Ist sie nahe Zufall, bringt das Profil räumlich wenig Neues, die Streuung der Gewichte (Baustein 2) aber schon.

### 2.5 Recovery und Nulltest

Weil `01` die wahren Werte kennt, lässt sich prüfen, ob die Kette funktioniert:

- **Option `--profile K` in `01_survey_simulieren.py`:** Die latenten Konstrukte kommen aus einer Mischung von K Profilen mit festgelegten Mittelwerten und Anteilen. Profilzugehörigkeit hängt per Logit von Alter, Kindern, Auto und Bildung ab. Die wahren Werte stehen in `daten/wahre_parameter.json` unter `profile`. Standard bleibt K = 1, also unverändert.
- **Test A (Recovery):** wahres K = 4. Erwartung: BIC wählt 4, bereinigter Rand-Index ≥ 0,6, Profilmittel im 95-%-Intervall, Klassifikations-Koeffizienten im Intervall. Schwellen sind Vorschläge und werden **vor** dem Lauf in der Präregistrierung festgehalten.
- **Test B (Nulltest):** wahres K = 1, also wie heute. Erwartung: BIC wählt 1 oder 2, und die Pipeline schaltet dann auf „keine Profile“ zurück. Findet sie hier 4 Klassen, ist die LPA auf diesen Daten nicht vertrauenswürdig.
- **Power:** Tests A und B mit n = 400, 800 und 1.500 (je 50 Wiederholungen, wenige Minuten). Das ergänzt die Power-Analyse in `06` um die Frage, wie viele Befragte echte Profile brauchen.

### 2.6 Was die Profile im ABM bewirken

- Profil als Kovariate im Hazard- und Reaktionsmodell (Interaktion mit Nachbarn und Warnung), siehe Baustein 2.
- `bbk_index` und Vorrat sind **Folge** eines Profils (Vorsorgende haben mehr Vorrat), keine Indikatoren. Darum nur als externe Prüfung: Unterscheiden sich die Profile im Vorrat in die erwartete Richtung?
- Neue Ausgabe in `simuliere()`: alle bisherigen Anteile zusätzlich **je Profil** (z. B. `je_luecke_lang_p2`), damit man sieht, wen die Lücke trifft.

---

## 3. Baustein 2: Heterogene, hierarchisch geschätzte Parameter

### 3.1 Ziel

Statt eines festen Koeffizienten je Merkmal hat jeder Agent eigene Gewichte für die Reaktion auf **Nachbarn, Warnung und Umweltreiz**. Die Streuung wird aus den Daten geschätzt und nicht gesetzt. In der Ökonomie heißt das Mixed Logit (Train 2009), in der Psychologie hierarchisches bzw. Mehrebenenmodell (Gelman & Hill 2007).

### 3.2 Modell

Diskretes Hazardmodell wie bisher (cloglog, Offset `log(intervall_h)`, siehe `hazard_modell.py`), erweitert um:

```
eta_ijt = x_ijt' β  +  u_i  +  b_i,nachbarn · nachbarn_ij  +  b_i,warnung · warnung_ij  +  b_i,umwelt · umwelt_ij
          + Σ_k 1[profil_i = k] · (γ_k + δ_k,nachbarn · nachbarn_ij + δ_k,warnung · warnung_ij)
(u_i, b_i) ~ N(0, Σ)      Σ = diag(τ) · Ω · diag(τ),  Ω mit LKJ-Prior
```

- i = Person, j = Vignette (3 je Person), t = Intervall (5 je Vignette).
- Profile gehen mit ihren **Wahrscheinlichkeiten** ein (Mittel über Profile), nicht als harte Zuordnung.
- Das Reaktionsmodell (MNL: adaptiv, informieren, abwarten, maladaptiv) bekommt zufällige Achsenabschnitte je Alternative und Person. Mehr gibt eine Reaktion je Vignette nicht her.

### 3.3 Werkzeug

| Option | Vorteil | Nachteil |
|---|---|---|
| **PyMC** (empfohlen) | Python, passt zur Pipeline; volle Posterior für die Unsicherheit im ABM | neue Abhängigkeit, Installation auf dem Mac prüfen (Python 3.10); Laufzeit geschätzt 5–20 min |
| R `glmmTMB` / `lme4` | schnell, cloglog möglich | zweite Sprache in der Pipeline (`messmodell_cfa.R` ist bisher nur Beilage) |
| eigener ML-Schätzer in `02` erweitern | keine neue Abhängigkeit | Integration über mehrere Zufallseffekte aufwendig und fehleranfällig |

Ausgabe: `daten/parameter.json` bekommt einen neuen Block `handeln_hier` (Mittelwerte je Profil, τ, Ω) und eine Datei `ergebnisse/posterior_handeln.npz` mit 1.000 Posterior-Ziehungen.

**Wichtig für `survey/codebook_pruefen.py`:** Das Skript bricht bei unbekannten Schlüsseln ab. Die neuen Schlüssel müssen vorher mit dem Methodik-Thread (Besitzer von `survey/`) abgestimmt werden.

### 3.4 Was im ABM passiert

Je Monte-Carlo-Lauf:

1. Eine Posterior-Ziehung der Hyperparameter wählen (so wandert die **Schätzunsicherheit** in die Streuung der Ergebnisse, was Version 1 nicht kann).
2. Für jeden Agenten `b_i ~ N(μ_profil, Σ)` ziehen.
3. `eta` nutzt `b_i` statt des festen Koeffizienten.

Schalter: `szenario["parameter_modus"] = "fest"` (V1, Standard) | `"hierarchisch"`. Der Regler `sozial_faktor` (B3 = 2,0, D4 = 0,5) wirkt weiter als Multiplikator auf den individuellen Nachbareffekt.

### 3.5 Identifizierbarkeit und Recovery

Mit drei Vignetten je Person variiert `nachbarn` innerhalb einer Person nur dreimal, `warnkanal` ebenso. Eine eigene Steigung je Person ist damit nur schwach bestimmt. Erwartung: Die **Streuung** τ ist schätzbar, die individuellen Werte b_i werden stark geschrumpft. Für das ABM genügt τ, denn es zieht neue b_i aus der Verteilung.

- **Option `--heterogen` in `01`:** wahre zufällige Steigungen mit τ_nachbarn = 0,8 und τ_warnung = 0,5 (Annahmen, als Recovery-Ziel). Standard aus.
- **Recovery:** 95-%-Intervalle von μ und τ, Abdeckung über 50 Wiederholungen. Simulation-Based Calibration (Talts et al. 2018) als strengere Variante, falls Zeit bleibt.
- **Nulltest:** wahres τ = 0. Das Modell soll τ nahe 0 schätzen und das ABM damit Version 1 reproduzieren.
- **Ergebnis-Recovery (neu und für das DLR interessant):** Das ABM einmal mit den wahren und einmal mit den geschätzten Parametern laufen lassen. Unterscheiden sich `je_luecke_lang` und Spitzenlast der Leuchttürme um weniger als die Monte-Carlo-Streuung? Das prüft nicht nur den Schätzer, sondern ob seine Fehler für die Aussagen des Modells zählen.
- **Design-Hinweis für echte Erhebung:** Wenn individuelle Steigungen wichtig werden, braucht es mehr Vignetten je Person (z. B. 5 statt 3). Das wäre eine Rückmeldung an den Methodik-Thread, keine Änderung jetzt.

---

## 4. Baustein 3: Soziales Netzwerk auf Haushaltsebene

### 4.1 Struktur

Knoten sind die rund 27.850 Haushalte eines Replikats (Gemeinschaftsunterkünfte: jede Person ein Knoten, wie heute). Personen erben die Kanten ihres Haushalts. Drei Schichten, getrennt gespeichert, weil sie unterschiedlich wirken:

| Schicht | Bildung | Größe (Annahme) | Belege und Unsicherheit |
|---|---|---|---|
| **N Nachbarschaft** | Haushalte derselben 100-m-Zelle und der 8 Nachbarzellen; Wahrscheinlichkeit sinkt mit Zellabstand; Gemeinschaftsunterkunft nur intern | Mittel 4 (Spanne 2–8) je Haushalt | Größe **unbelegt**. Kennen ≠ helfen. Ein Survey-Item würde sie messen (4.6). |
| **F Familie außerhalb des Haushalts** | Eltern ↔ erwachsene Kinder und Geschwister über Altersabstand (Eltern 20–40 Jahre älter); Anteil in der Stadt nach Entfernungsverteilung | 0–3 Kanten in der Stadt; Kanten **nach außerhalb** als Merkmal „hat Verwandte außerhalb“ | Wohnentfernung zwischen Eltern und Kindern: SHARE-Auswertungen (Hank 2007); Werte für Deutschland **zu prüfen**. Kanten nach außerhalb sind zugleich das **Ziel** für `gebiet_verlassen`. |
| **B Bekannte / Freunde** | Homophilie nach Altersgruppe (McPherson et al. 2001); Distanzabfall P ∝ d^−α innerhalb der Stadt (Lambiotte et al. 2008; Backstrom et al. 2010) | Mittel 3 (Spanne 1–6) in der Stadt | α und Größe **zu prüfen**. Netzgröße nach Alter: Deutscher Alterssurvey (DEAS) als Quelle für ab 40-Jährige, Werte **zu prüfen**. |

**Isolation:** Ein Anteil der Haushalte hat keine F- und B-Kanten. Der Anteil steigt mit Alter und Einpersonenhaushalt. Anker: DEAS-Auswertungen zu sozialer Isolation (zu prüfen). Klinenberg (2002) beschreibt für die Hitzewelle in Chicago 1995, dass allein lebende, isolierte Ältere besonders gefährdet waren. Das ist ein qualitatives Muster, keine Zahl für das Modell.

**Speicherung:** `bevoelkerung/netzwerk.py` erzeugt je Replikat `bevoelkerung/agenten/netz_rXX.npz` (dünn besetzte Matrizen im CSR-Format je Schicht, Index = Haushalt). Seed fest, damit reproduzierbar. Größenordnung: etwa 280.000 Kanten, unter 5 MB je Replikat, Erzeugung wenige Sekunden.

### 4.2 Was über die Kanten läuft

| Mechanismus | V1 heute | V2 | Kanal-Bedingung |
|---|---|---|---|
| **Herdeneffekt** (Hinweisreiz `nachbarn`) | Anteil der 8 nächsten Personen, die schon los sind | gewichteter Anteil der **N-Kontakte**, die los sind; F/B nur, wenn sie davon erzählen können | N: immer (man sieht es). F/B: nur mit Mobilfunk oder Besuch. Die Vignette fragt nach „Nachbarn“, darum bleibt N die Hauptquelle, sonst wäre der geschätzte Koeffizient falsch übertragen. |
| **Warnung weitergeben** (`kanal_nachbarn`) | Wahrscheinlichkeit × Anteil gewarnter Nachbarn | gleiche Regel, aber über N (persönlich) und F/B (nur mit Netz) | Mobilfunkausfall schneidet F/B ab: Damit wird der Compound-Effekt Netz × Information realistischer. |
| **Gerüchte** (neu, optional) | – | falsche Information (z. B. „Strom ist morgen früh wieder da“ senkt Bedrohung; „Laden X hat offen“ erhöht Nachfrage dort) verbreitet sich wie Warnungen, wird durch offizielle Warnung korrigiert | **Alle Parameter unbelegt.** Rubin & Rogers (2019) betonen das Informationsbedürfnis, nicht Gerüchte. Darum nur als Sensitivität, Standard aus. |
| **Nachbarschaftshilfe** (neu) | – | Haushalte mit Überschuss (Vorrat über Schwelle, Gaskocher, Auto, Batterieradio) helfen Kontakten in der Versorgungslücke oder mit offenem Akutfall: Essen/Wasser teilen, Information bringen, zum Leuchtturm fahren, nach Älteren sehen | N und F in der Stadt: immer; B: nur nach Kontakt (Netz oder zufälliger Besuch). Wirkung: `vorrat`/`wasser` des Empfängers steigt, der Geber verliert entsprechend; Fahrt zum Leuchtturm erzeugt Autofahrt. |
| **Abreise** | `gebiet_verlassen` ohne Ziel | nur möglich mit F-Kante nach außerhalb (oder Hotel, kleiner Restanteil) | Ändert den Anteil Abreisender. Musterprüfung M3 (Texas) beobachten. |

**Hilfe-Parameter** (alle **Annahmen**, mit Spanne für die Sensitivität): Bereitschaft zu helfen (Standard 0,5 je Kontakt und Tag, Spanne 0,2–0,8), Schwelle für Überschuss (Vorrat ≥ 5 Tage), Menge (1 Tag Vorrat je Hilfe), Vorrang für ältere und kranke Kontakte. Belegt ist nur die Richtung: Altruismus überwiegt (Rubin & Rogers 2019) und Nachbarn verhielten sich überwiegend gut (Spanien 2025, CIS 3513).

### 4.3 Theorieanschluss

Der Herdeneffekt über einen Anteil der Kontakte ist ein **Schwellenmodell** (Granovetter 1978). Auf Netzen hängt die Ausbreitung stark von Gradverteilung und Clustering ab (Watts 2002). Verhalten, das soziale Bestätigung braucht, verbreitet sich über dichte Nachbarschaften besser als über lange Kanten (Centola & Macy 2007). Das gibt eine prüfbare Vorhersage: In Version 2 sollten Kaskaden **lokaler** werden als im k-nächste-Nachbarn-Netz von Version 1. Für die Resilienz ist soziales Kapital ein zentraler Faktor (Aldrich 2012; Aldrich & Meyer 2015).

### 4.4 Neue Kennzahlen

- `je_luecke_lang` je Gruppe: isoliert vs. eingebunden, allein lebend ab 75, je Profil.
- `hilfen`, `hilfe_fahrten`: wie viel Versorgung über das Netz statt über Läden und Leuchttürme läuft.
- `warnung_ueber_netz`: Anteil der Warnungen, die über F/B/N ankamen.
- Kaskadengröße und räumliche Ballung des Herdeneffekts (Moran's I der Losgeh-Zeit über die 100-m-Zellen).

**Kernaussage für das DLR**, falls die Ergebnisse sie tragen: „Die Versorgungslücke konzentriert sich bei X % der Haushalte ohne Kontakte. Eine Kontaktliste für Ältere in der Nachbarschaft wirkt wie Y zusätzliche Kräfte im Leuchtturm.“ Daraus wird ein neuer Hebel **D5 Nachbarschaftsnetz** (z. B. Paten für allein lebende Ältere). Ob er wirkt, ist offen. Der Hebel wird erst nach der Freigabe in `szenario.json` aufgenommen.

### 4.5 Prüfungen des Netzes selbst

- Gradverteilung je Schicht und Altersgruppe, Clustering, Anteil Isolierter, Anteil Kanten innerhalb derselben Zelle. Vergleich mit DEAS-/SHARE-Werten (zu prüfen).
- **Nullmodell:** Kanten zufällig neu verdrahten, Gradfolge bleibt erhalten (Konfigurationsmodell). Ändern sich die Ergebnisse dabei nicht, zählt nur die Zahl der Kontakte und nicht wer mit wem. Das ist eine wichtige ehrliche Aussage, so oder so.
- Vergleich mit Version 1 (k = 8 nächste Personen) bei abgeschalteter Hilfe: Wie stark verschiebt allein die Netzstruktur die Ergebnisse?

### 4.6 Vorschlag für neue Fragebogen-Items (nur Vorschlag, Besitzer: Methodik-Thread)

Damit Netz und Hilfe später aus echten Daten kommen:

- Zahl der Haushalte in der Nachbarschaft, die man um Hilfe bitten könnte (0, 1–2, 3–5, mehr als 5).
- Angehörige oder Freunde in höchstens 15 Minuten zu Fuß bzw. in der Stadt (ja/nein, Anzahl).
- Verwandte außerhalb, bei denen man unterkommen könnte (ja/nein, Entfernung).
- Würden Sie Nachbarn mit Lebensmitteln, Wasser oder einer Fahrt helfen? (1–5)
- Kurzform einer Skala zum sozialen Zusammenhalt in der Nachbarschaft. Welche Skala sich eignet, muss der Methodik-Thread recherchieren. Ich nenne hier bewusst keine, um keine Quelle zu erfinden.

---

## 5. Schnittstellen

### 5.1 `bevoelkerung/`

| Datei | Änderung | Veröffentlichung |
|---|---|---|
| `02_seed_campusfile.py` | Bildung aus dem Campus-File mitnehmen | Skript ja, Seed **nein** (gitignored wie bisher) |
| `merkmale.py` | Spender innerhalb des gezogenen Profils (Schalter `profil_hotdeck`, Standard aus) | Skript ja |
| neu `profile_zuweisen.py` | Spalten `profil`, `profil_p1…pK` je Person | Skript ja, Ergebnis nein |
| neu `netzwerk.py` | `netz_rXX.npz` je Replikat | Skript ja, **Netzdateien nein** (sie hängen an den Campus-File-Haushalten), nur Kennzahlen und Abbildungen |
| `bevoelkerung.py` | `lade_fuer_abm(..., netz=False)` gibt bei `netz=True` zusätzlich `raum["netz"]` zurück | Skript ja |
| `pruefen.py` | Tests: V1-Gleichheit bei ausgeschalteten Schaltern, Netz symmetrisch, keine Kante innerhalb eines Haushalts, Profilanteile ≈ Vorhersage | ja |

**Campus-File:** Profile und Hierarchie werden nur aus den (simulierten oder echten) Befragten geschätzt, nicht aus dem Campus-File. Das Campus-File liefert weiterhin nur Haushaltsstruktur und künftig Bildung. Alles, was je Agent gespeichert wird (Profile, Netz), bleibt lokal. Für eine öffentliche Version laufen Profile und Netz auch auf dem **Ersatz-Seed** (`seed="ersatz"`); das muss `netzwerk.py` von Anfang an unterstützen.

### 5.2 `abm.py`

Neue Schlüssel in `STANDARD_SZENARIO` (alle mit V1-Standard):

```
"parameter_modus": "fest",        # "fest" (V1) | "hierarchisch"
"profile_aktiv": False,
"netzwerk_modus": "knn",          # "knn" (V1: raum["nachbarn"]) | "haushalt_netz"
"netz_schichten_sicht": ["N"],    # wer den Herdeneffekt auslöst
"netz_kontakt_ohne_mobilfunk": 0.1,   # Annahme: Besuchswahrscheinlichkeit/Tag für F/B ohne Netz
"hilfe_aktiv": False, "hilfe_bereitschaft": 0.5, "hilfe_schwelle_tage": 5, "hilfe_menge_tage": 1,
"geruechte_aktiv": False, ...,
"abreise_braucht_ziel": False,
```

Technisch ersetzt `nb_anteil(maske)` bei `netzwerk_modus = "haushalt_netz"` den Index-Zugriff `maske[raum["nachbarn"]].mean(1)` durch eine dünne Matrixmultiplikation `A @ maske_haushalt / grad`. Bei 27.850 Knoten und rund 280.000 Kanten kostet das je Stunde Millisekunden. **Erwartete Laufzeit je Lauf** mit Hilfe-Logik: 3–5 s statt 2,8 s (Schätzung).

`szenario_zusammenbauen` bricht bei unbekannten Schlüsseln ab. Darum müssen 05, 07, 08, 09, 10, `st_augustin/02` und `validierung/` erst nach der Erweiterung von `abm.py` die neuen Schlüssel setzen. Ohne die neuen Schlüssel laufen sie unverändert weiter.

**Gitter-Modus (2.500 Agenten, Web-Demo, Spiel):** Profile und Hierarchie funktionieren auch ohne Bevölkerung. Das Netz gibt es nur mit Bevölkerung. Die JS-Portierung in `web/index.html` bekommt höchstens Profile und Hierarchie. Das Netz bleibt der Python-Version und der Karte vorbehalten. Diese Entscheidung kann Marvin auch anders treffen.

### 5.3 Schätzpipeline

```
01_survey_simulieren.py  [--profile K] [--heterogen]   (Standard wie heute)
02_auswertung.py         (unverändert)
02b_profile.py           LPA + Klassifikationsmodell -> daten/profile.json
02c_hierarchisch.py      hierarchisches Hazard + MNL -> parameter.json:handeln_hier, posterior_handeln.npz
survey/codebook_pruefen.py (neue Schlüssel eingetragen)
bevoelkerung/profile_zuweisen.py, bevoelkerung/netzwerk.py
```

`02b` und `02c` stehen als eigene Skripte da, damit `02_auswertung.py` und seine Recovery stabil bleiben.

---

## 6. Validierung

### 6.1 Gegen die POM-Muster (M1–M10)

Die Präregistrierung (`validierung/muster.json`, SHA-256 eingefroren) bleibt **unverändert**. Version 2 wird gegen dieselben Muster mit denselben Ampelregeln geprüft. Damit die Muster Prüfsteine bleiben und keine Kalibrierziele werden, gilt:

1. **Vor** dem ersten V2-Lauf wird ein Nachtrag zur Präregistrierung geschrieben (`validierung/praeregistrierung_v2.md` mit eigenem Hash). Er hält die erwarteten Richtungen fest:
   - M1/M1b (Leuchtturm-Nutzung Berlin): Hilfe im Netz sollte die Last senken. Erwartung: gleich oder grüner.
   - M3 (Texas, Anteil, der das Zuhause verlässt): Abreise nur mit Ziel senkt den Anteil Abreisender, Hilfe senkt Einkaufsgänge. Richtung offen.
   - M10 (Münsterland, nach ca. 5 h erst die Hälfte informiert; V1 gelb, informiert zu schnell): Mundpropaganda über ein realistisches Netz könnte langsamer sein. **Hypothese, kein Tuning-Ziel.**
   - M5, M8, M9 (Warnkanäle): sollten sich kaum ändern.
2. Kein Parameter von Version 2 wird an M1–M10 angepasst. Wenn ein Muster rot wird, wird das berichtet, nicht weggestellt.
3. **Tabelle V1 vs. V2** je Muster (Ampel, Wert, Intervall) in `report/validierung.md`, Teil „Version 2“.

### 6.2 Neue, nur explorative Muster

Nicht präregistriert, darum ausdrücklich explorativ:

- **Isolierte Ältere tragen einen überproportionalen Teil der Lücke** (qualitativ nach Klinenberg 2002; Rubin & Rogers 2019). Prüfgröße: Verhältnis `je_luecke_lang` isoliert/eingebunden > 1.
- **Nachbarn verhalten sich überwiegend hilfsbereit** (Spanien 2025: 88 % gut/sehr gut). Das ist nur eine Plausibilitätsprüfung: Hilfe darf im Modell nicht selten sein.

### 6.3 Sensitivität

Morris (und Sobol für die wichtigsten Faktoren) mit den bisherigen Faktoren plus: mittlere Netzgröße N/F/B, Isolationsanteil, Distanzabfall α, Hilfebereitschaft, Hilfeschwelle, Skalierung von τ (0 = keine Streuung bis 1,5), Zahl der Profile (Strukturvariante). Frage: Verdrängen Netz- und Hilfeparameter den sozialen Faktor als wichtigsten Treiber? Wenn ja, ist das eine neue zentrale Unsicherheit und gehört in den Report.

### 6.4 Bestehendes, das weiter laufen muss

Puls-/Hysteresetest (V4), Recovery in `02` (unverändert), Codebook-Prüfung, `bevoelkerung/pruefen.py`, Gegencheck durch den Review-Thread.

---

## 7. Was danach neu laufen muss

| Schritt | Besitzer | Was sich ändert | Laufzeit (Mac, Schätzung) |
|---|---|---|---|
| 01, 02, 02b, 02c, Codebook | C + Methodik | neue Parameterblöcke | 15–30 min (PyMC) |
| Bevölkerung: Profile + Netz für 20 Replikate (+ Ersatz-Seed) | Bevölkerungs-Thread | neue Spalten, `netz_rXX.npz` | 5 min |
| 03, 05 (inkl. 2^4-Faktorial), 07, 09 | C | V2-Schalter an; Faktorial um Faktor „Netz/Hilfe an/aus“ erweitern (2^5 = 32 Zellen) | ca. 60–90 min (Faktorial wird doppelt so groß) |
| Validierung (Muster, Morris, Sobol, Puls) | Validierungs-Thread | neue Faktoren, V1/V2-Tabelle | ca. 45–60 min |
| 08 Lagebild, 10 Bayes-Netz | G | Trainingsdaten aus V2; neuer Knoten „Netzhilfe“ möglich | ca. 10 min |
| Karte Sankt Augustin (`st_augustin/02–04`) | F | Lücke je Profil und für Isolierte auf der Karte; Netz nicht anzeigen (Datenschutz-Optik, auch wenn simuliert) | ca. 10 min |
| 06 Power | D | LPA-Power aus 2.5 aufnehmen | 5 min |
| Doku: README, Report, ODD (Abschnitte Heterogenität, Interaktion, Kollektive), Annahmen-Register (alle neuen Annahmen mit Spanne), TRACE | E | neue Kapitel | 1–2 h |
| Web-Demo, Spiel | B, A | nach Entscheidung (5.2) | 1–2 h |
| Website / Paper | Website-Thread | nur nach Marvins Freigabe | – |

`alles_ausfuehren.sh` bekommt nach Schritt 2 die Schritte 2b und 2c sowie die Bevölkerungs-Schritte (Profile, Netz).

---

## 8. Aufwand und Reihenfolge

| Paket | Inhalt | Bauzeit (Thread) | parallel zu |
|---|---|---|---|
| **P0** | Abstimmung der Schlüsselnamen mit dem Methodik-Thread; Nachtrag zur Präregistrierung | 0,5 h | – |
| **P1** | `01` Optionen `--profile`, `--heterogen`, `geschlecht`, `bildung`; `02b_profile.py` mit Recovery und Nulltest | 2–3 h | P3 |
| **P2** | `02c_hierarchisch.py` (PyMC), Recovery, Ergebnis-Recovery | 3–4 h | P3 (nach P1) |
| **P3** | `netzwerk.py`, Bildung aus dem Campus-File, Netzprüfungen, Nullmodell | 2–3 h | P1 |
| **P4** | `abm.py`: Schalter, Netz-Herde, Warnung, Hilfe, Abreise mit Ziel, Gerüchte (optional), V1-Gleichheitstest | 2–3 h | nach P1–P3 |
| **P5** | Neuläufe (Abschnitt 7) | 2–3 h Rechenzeit | teils parallel |
| **P6** | Doku, ODD, Register, Review-Gegencheck | 2–3 h | nach P5 |

**Summe:** etwa 9–13 Stunden Bauzeit und 2–3 Stunden Rechenzeit. Mit drei parallelen Threads (P1/P2, P3, danach P4) ist das in **einem Arbeitstag** machbar, Doku und Review eingerechnet eher anderthalb.

**Abkürzung, falls die Zeit knapp ist:** Zuerst nur **Baustein 3 (Netz + Hilfe)** und τ für den Nachbareffekt aus Baustein 2. Das liefert die stärkste neue Aussage (isolierte Ältere). Profile kommen als zweiter Schritt, sobald echte Befragungsdaten da sind. Auf simulierten Daten ohne echte Profile ist ihr Erkenntniswert ohnehin begrenzt (2.4, 2.5).

**Voraussetzung:** Version 1 ist abgeschlossen (Endlauf, Validierung, Doku). Version 2 entsteht so, dass Version 1 jederzeit gleich bleibt (Schalter, Gleichheitstest), am besten auf einem eigenen Git-Zweig, sobald das Repo angelegt ist.

---

## 9. Quellen

Alle Angaben sind echte Werke. Bibliografische Details (Seiten, Hefte) vor der Veröffentlichung **prüfen**. Volltexte wurden für diesen Plan nicht gelesen, außer wo `kontext/empirie_stromausfaelle.md` sie schon auswertet.

**Latente Profile**
- Nylund, K. L., Asparouhov, T. & Muthén, B. O. (2007). Deciding on the number of classes in latent class analysis and growth mixture modeling: A Monte Carlo simulation study. *Structural Equation Modeling, 14*(4), 535–569.
- Bauer, D. J. & Curran, P. J. (2003). Distributional assumptions of growth mixture models: Implications for overextraction of latent trajectory classes. *Psychological Methods, 8*(3), 338–363.
- Vermunt, J. K. (2010). Latent class modeling with covariates: Two improved three-step approaches. *Political Analysis, 18*(4), 450–469.
- Asparouhov, T. & Muthén, B. (2014). Auxiliary variables in mixture modeling: Three-step approaches using Mplus. *Structural Equation Modeling, 21*(3), 329–341.
- Spurk, D., Hirschi, A., Wang, M., Valero, D. & Kauffeld, S. (2020). Latent profile analysis: A review and "how to" guide of its application within vocational behavior research. *Journal of Vocational Behavior, 120*, 103445.

**Heterogene Parameter**
- Train, K. E. (2009). *Discrete Choice Methods with Simulation* (2. Aufl.). Cambridge University Press.
- Gelman, A. & Hill, J. (2007). *Data Analysis Using Regression and Multilevel/Hierarchical Models.* Cambridge University Press.
- Talts, S., Betancourt, M., Simpson, D., Vehtari, A. & Gelman, A. (2018). Validating Bayesian inference algorithms with simulation-based calibration. arXiv:1804.06788.

**Netzwerk und soziale Ansteckung**
- McPherson, M., Smith-Lovin, L. & Cook, J. M. (2001). Birds of a feather: Homophily in social networks. *Annual Review of Sociology, 27*, 415–444.
- Granovetter, M. (1978). Threshold models of collective behavior. *American Journal of Sociology, 83*(6), 1420–1443.
- Watts, D. J. (2002). A simple model of global cascades on random networks. *PNAS, 99*(9), 5766–5771.
- Centola, D. & Macy, M. (2007). Complex contagions and the weakness of long ties. *American Journal of Sociology, 113*(3), 702–734.
- Lambiotte, R., Blondel, V. D., de Kerchove, C., Huens, E., Prieur, C., Smoreda, Z. & Van Dooren, P. (2008). Geographical dispersal of mobile communication networks. *Physica A, 387*(21), 5317–5325.
- Backstrom, L., Sun, E. & Marlow, C. (2010). Find me if you can: Improving geographical prediction with social and spatial proximity. *Proceedings of WWW 2010*, 61–70.
- Hank, K. (2007). Proximity and contacts between older parents and their children: A European comparison. *Journal of Marriage and Family, 69*(1), 157–173.
- Deutscher Alterssurvey (DEAS), Deutsches Zentrum für Altersfragen, Berlin. Werte zu Netzwerkgröße und Isolation **zu prüfen** (Welle und Tabelle heraussuchen).

**Resilienz, soziales Kapital, Verhalten bei Stromausfall**
- Aldrich, D. P. (2012). *Building Resilience: Social Capital in Post-Disaster Recovery.* University of Chicago Press.
- Aldrich, D. P. & Meyer, M. A. (2015). Social capital and community resilience. *American Behavioral Scientist, 59*(2), 254–269.
- Klinenberg, E. (2002). *Heat Wave: A Social Autopsy of Disaster in Chicago.* University of Chicago Press.
- Rubin, G. J. & Rogers, M. B. (2019). Behavioural and psychological responses of the public during a major power outage: A literature review. *International Journal of Disaster Risk Reduction, 38*, 101226.
- Centro de Investigaciones Sociológicas (2025). Estudio nº 3513 (Spanien, Stromausfall April 2025). Ausgewertet in `kontext/empirie_stromausfaelle.md`.

**Daten**
- Zensus 2022, Gitterzellen; Mikrozensus-Campus-File 2010 (FDZ). Siehe `bevoelkerung/README.md`. Campus-File-Daten und alle daraus abgeleiteten Agenten- und Netzdateien werden **nicht veröffentlicht**.

---

## 10. Offene Entscheidungen für Marvin

1. **Bauen oder nur als Ausblick ins Paper?** Empfehlung: bauen, aber in der Reihenfolge Netz + Hilfe zuerst (8, Abkürzung).
2. **PyMC als neue Abhängigkeit?** Empfehlung: ja.
3. **Web-Demo und Spiel:** nur Profile/Hierarchie oder ganz bei Version 1 bleiben? Empfehlung: Web bei V1 lassen, V2 zeigt die Karte.
4. **Neue Fragebogen-Items (4.6)** an den Methodik-Thread geben? Sie würden die SoSci-Version ändern.
