# Synthetische Bevölkerung von Sankt Augustin (1:1)

**Alle Personen und Haushalte hier sind simuliert.** Keine Zeile beschreibt einen echten
Menschen. Die Bevölkerung trifft die Zensus-2022-Zahlen für Sankt Augustin; die
Verhaltensmerkmale stammen aus den ebenfalls simulierten Befragten des Projekts
(`daten/personen_skalen.csv`).

Ergebnis: 20 Replikate mit je **56.060 Personen** in rund 27.300–27.900 Haushalten (davon
993 Personen in Gemeinschaftsunterkünften), jede Person mit Haushalt, 100-m-Gitterzelle,
Koordinate, Alter, Geschlecht, Familienstand, Rolle im Haushalt, Wohnmerkmalen und allen
Spalten, die `abm.py` braucht.

## Methode in fünf Schritten

| Schritt | Datei | Was passiert | Laufzeit |
|---|---|---|---|
| 1 | `01_zensus_holen.py` | 17 Tabellen des Zensus-2022-Gitters (100 m) laden, auf die 1.254 bewohnten Zellen von Sankt Augustin zuschneiden (gleiche Zellen wie `st_augustin/`) | 34 s |
| 2 | `02_seed_campusfile.py` | Seed = ganze Haushalte aus dem **Mikrozensus-Campus-File 2010**; zusätzlich ein regelbasierter **Ersatz-Seed** zum Vergleich | 7 s |
| 3 | `03_ipu_synthese.py` | IPU-Gewichtung je Zone (Ye et al. 2009), ganzzahlig machen (TRS), auf 100-m-Zellen verteilen, Merkmale zuweisen (`merkmale.py`) | 115 s für 20 Replikate |
| 4 | `04_validierung.py` | SRMSE gegen gefittete und zurückgehaltene Zensus-Tabellen, beide Seeds | 19 s |
| 5 | `05_abm_lauf.py` | echter ABM-Lauf mit allen 56.060 Agenten (Zeit, Speicher) | 4 s |

Selbsttest: `pruefen.py` (2 s). Reihenfolge für einen kompletten Neuaufbau:

```bash
.venv/bin/python bevoelkerung/01_zensus_holen.py
.venv/bin/python bevoelkerung/02_seed_campusfile.py
.venv/bin/python bevoelkerung/03_ipu_synthese.py
.venv/bin/python bevoelkerung/03_ipu_synthese.py --seed ersatz
.venv/bin/python bevoelkerung/04_validierung.py
.venv/bin/python bevoelkerung/05_abm_lauf.py
.venv/bin/python bevoelkerung/pruefen.py
```

(Gemessen am 17.12.2026 auf einem Mac mit Apple-Silicon-Prozessor, Python 3.10.)

### Seed: Mikrozensus-Campus-File 2010

Der Zensus liefert nur Ränder („so viele Zweipersonenhaushalte, so viele 70- bis 79-Jährige“).
Wer mit wem zusammenlebt, kommt aus dem Seed. Verwendet:

- 8.811 westdeutsche Privathaushalte am Hauptwohnsitz (18.199 Personen) und 267 Personen in
  Gemeinschaftsunterkünften (ganz Deutschland, sonst zu wenige).
- Haushalts-ID = Land × Auswahlbezirk × Haushaltsnummer (die „systemfreien“ Nummern
  wiederholen sich zwischen Ost und West; ohne das Land fallen 2.403 Haushalte zusammen).
- Rolle im Haushalt aus dem Lebensformenkonzept (ef27/ef35) der Lebensform der ersten Person:
  Bezugsperson, Ehe-/Lebenspartner(in), lediges Kind, weitere Person. Daraus Haushaltstyp
  (wie Zensus „Typ des privaten Haushalts nach Familien“), Seniorenstatus und Lebensform.
- Startgewicht der IPU = Hochrechnungsfaktor (ef952).
- Alle Variablen und Codes: `campusfile_zuordnung.json` (geprüft gegen das Schlüsselverzeichnis).

Der **Ersatz-Seed** (9.500 Haushalte nach eigenen Annahmen) wird immer mitgeschrieben und
durchläuft dieselbe Synthese (`03 … --seed ersatz`), damit sich zeigen lässt, was echte
Mikrodaten bringen.

### Synthese

IPU passt je Zone (1-km-Zellen, unter 500 Einwohnern zusammengelegt, 23 Zonen) gleichzeitig
Haushaltsränder (Größe 1–6+, Typ, Seniorenstatus, GU-Zahl) und Personenränder (Alter in
10er-Gruppen) an. Mittlere relative Abweichung nach IPU je Zone: Median 1,5 %, höchstens 3,6 %.
Danach werden die Haushalte so auf die 100-m-Zellen verteilt, dass jede Zelle **genau** ihre
Zensus-Einwohnerzahl hat. Details und Kommentare: `ipu.py`, `03_ipu_synthese.py`.

## Validierung

SRMSE = RMSE / Mittel der Zensuswerte (0 = perfekt), Mittel über 20 Replikate (Streuung
zwischen Replikaten ≤ 0,02). „Gefittet“ war in der IPU, „held-out“ nie.

| Tabelle | Rolle | Stadt Campus | Stadt Ersatz | Zone Campus | Zone Ersatz | Zelle Campus | Zelle Ersatz |
|---|---|---|---|---|---|---|---|
| Alter 10er | gefittet | 0,021 | 0,038 | 0,061 | 0,081 | 0,42 | 0,42 |
| Haushaltsgröße | gefittet | 0,035 | 0,015 | 0,080 | 0,072 | 0,77 | 0,78 |
| Haushaltstyp | gefittet | 0,036 | 0,020 | 0,071 | 0,069 | 0,80 | 0,83 |
| Seniorenstatus | gefittet | 0,010 | 0,010 | 0,033 | 0,038 | 0,36 | 0,39 |
| Alter 5 Klassen | held-out | 0,021 | 0,075 | 0,059 | 0,109 | 0,42 | 0,44 |
| **Familienstand** | held-out | **0,087** | 0,237 | **0,126** | 0,293 | 0,56 | 0,68 |
| **Lebensform** | held-out | **0,051** | 0,181 | **0,105** | 0,224 | 0,92 | 0,99 |
| Durchschnittsalter | held-out | – | – | – | – | 0,20 | 0,19 |
| Anteil ab 65 | held-out | – | – | – | – | 0,54 | 0,49 |
| Anteil unter 18 | held-out | – | – | – | – | 0,46 | 0,46 |
| Durchschn. Haushaltsgröße | held-out | – | – | – | – | 0,38 | 0,40 |

Volle Tabelle mit SD: `daten/validierung_tabelle.csv`. Abbildungen:
`ergebnisse/validierung_srmse.png`, `ergebnisse/validierung_anteile.png`.

Was man daraus lernt:

1. **Die gefitteten Ränder treffen beide Seeds** (Stadt und Zone gut). Das ist nur eine
   Funktionsprüfung: IPU optimiert genau darauf.
2. **Bei den zurückgehaltenen Tabellen ist das Campus-File klar besser**: Familienstand auf
   Stadtebene SRMSE 0,09 statt 0,24, Lebensform 0,05 statt 0,18. Der Ersatz-Seed hat zu wenige
   Verheiratete (38 % statt 47 %) und zu viele nichteheliche Paare (11 % statt 6 %); das waren
   meine Annahmen, und die Daten widerlegen sie. Die echten Haushalte liefern die
   Zusammenhänge, die der Zensus nicht vorgibt.
3. Strukturen ganz ohne Zensusvergleich (`daten/validierung_paare.csv`): Im Campus-Seed ist der
   Mann im Paar im Mittel 2,8 Jahre älter (Ersatz: 0,0), ab 80 sind 67 % Frauen (Ersatz 56 %),
   64 % der Frauen ab 75 sind verwitwet (Ersatz 36 %). Hier war der Ersatz-Seed blind.
4. **Auf Zellebene ist der SRMSE hoch (0,2–0,9)**, bei beiden Seeds fast gleich. Die Zellen sind
   klein (im Mittel 45 Einwohner) und die Zensuswerte sind durch die Cell-Key-Methode
   verrauscht und oft geheim. Die Zellverteilung steuert nur Einwohnerzahl (exakt), Größe und
   Alter. Für das ABM bedeutet das: Die Stadt und ihre Stadtteile (Zonen) stimmen, die einzelne
   100-m-Zelle nur grob.
5. Der Campus-Seed überschätzt Verwitwete (9,7 % statt 6,4 %) und unterschätzt nichteheliche
   Paare (4,6 % statt 6,1 %). Das passt zum Abstand von zwölf Jahren zwischen Seed (2010) und
   Rändern (2022).

## Schnittstelle für das ABM

```python
import json, abm
from bevoelkerung.bevoelkerung import lade_fuer_abm
agenten, raum = lade_fuer_abm(replikat=1, k=8)
param = json.load(open("daten/parameter.json"))
df = abm.simuliere(param, None, szenario={"einwohner_faktor": len(agenten) / 2500},
                   seed=1, raum=raum, agenten=agenten)
```

- `agenten`: eine Zeile je Person, alle 122 Spalten von `daten/personen_skalen.csv`
  (über den Hot-Deck-Spender, überschrieben durch die eigenen Werte der Synthese) plus
  Kennungen (`person_id`, `x`, `y`, `gitter_id`, `km_id`, `geschlecht`, `rolle`, `hh_typ`, `gu`).
- `haushalt_id` (int): gleiche Zahl = gleicher Haushalt; Bewohner von Gemeinschaftsunterkünften
  bilden je einen eigenen „Haushalt“.
- `haushaltsvertretung` (0/1): genau eine 1 je `haushalt_id`, nämlich die Person mit `rolle` 1
  (Bezugsperson der Hauptlebensform laut Campus-File). Ihre Einstellungen übernehmen die Kinder
  des Haushalts. Beide Spalten werden beim Laden aus dem Replikat durchgereicht.
- `raum["nachbarn"]`: die 8 nächsten Personen außerhalb des eigenen Haushalts (KD-Baum).
- `raum["mast"]`: Funkzelle = 1-km-Gitterzelle (38 Stück). Das ist eine Annahme, weil die
  echten Mast-Standorte fehlen.
- `lade_bevoelkerung(replikat)` gibt die volle Personentabelle zurück (z. B. für die Karte).

Echter Lauf (`daten/abm_lauf.json`, Standardszenario, 72 h): 56.060 Agenten laden 1,2–2,2 s,
`simuliere()` **2,8 s** (2.500-Agenten-Gitter: 0,3 s), Spitzenspeicher des Prozesses **607 MB** (zweite Messung nach der Merkmalskorrektur; erste Messung 2,2 s / 513 MB, die Werte schwanken mit der Rechnerlast).
`abm.py` blieb dabei unverändert. Die Kennzahlen liegen nahe am Gitterlauf
(z. B. Anteil, der bis 72 h mindestens einmal losgegangen ist: 93,9 % vs. 93,8 %). Das ist ein Lasttest und keine Aussage
über Sankt Augustin.

## Grenzen

- **Seed 2010, Ränder 2022.** Die Haushaltsstrukturen stammen aus dem Mikrozensus 2010
  (Westdeutschland, nicht NRW-spezifisch, nicht Sankt Augustin). IPU gleicht Alter,
  Haushaltsgröße, Typ und Seniorenstatus an 2022 an. Was nicht gefittet ist (Familienstand,
  Paarkonstellationen), bleibt auf dem Stand von 2010 (siehe Punkt 5 oben).
- Familienstand und Lebensform sind nicht gefittet, damit sie als Test dienen können. Für den
  produktiven Einsatz könnte man sie zusätzlich fitten.
- Gemeinschaftsunterkünfte: Die Zahl je Zelle ist geschätzt (Einwohner minus Haushalte ×
  mittlere Größe). Die Seed-Personen kommen aus ganz Deutschland, und es gibt kein Kind unter
  10 Jahren darunter.
- Kinder sind Agenten. Ihre Einstellungen übernehmen sie vom Spender ihrer Haushaltsvertretung.
- Verhaltensmerkmale (PMT, Vorrat, Kanäle) stammen aus den **simulierten** Befragten, nicht
  aus echten Daten. Wohnmerkmale kommen aus den Zellwerten des Zensus, Quoten aus
  `merkmale_annahmen.json`.
- Funkzelle = 1-km-Zelle, Nachbarschaft = räumlich nächste 8: beides vereinfacht.
- Geheimhaltung (Cell-Key-Methode, „–“) verzerrt kleine Kategorien; wir behandeln „–“ als 0
  und skalieren auf die Zonensumme.

## Quellen und Lizenzen

- Zensus 2022, Ergebnisse in Gitterzellen, Statistische Ämter des Bundes und der Länder,
  Datenlizenz Deutschland – Namensnennung 2.0 (Details: `daten/zensus_meta.json`).
- Mikrozensus 2010, Campus-File, Forschungsdatenzentren der Statistischen Ämter des Bundes und
  der Länder (https://campus-file-fdz.nrw.de/). Laut FDZ zur wissenschaftlichen Lehre
  kostenfrei. Genaue Zitierweise und DOI: **zu prüfen**.
- Methoden (Angaben **zu prüfen**): Ye, Konduri, Pendyala, Sana & Waddell (2009), IPU;
  Lovelace & Ballas (2013), TRS; Knudsen & Fotheringham (1986), SRMSE.

**Datenschutz und Lizenz:** Das Campus-File, der daraus gelesene Seed (`daten/seed_*.csv`)
und die Replikate (`agenten/`, das sind Kopien von Campus-File-Haushalten mit deren Kennung
`hh_seed`) bleiben lokal und stehen in `bevoelkerung/.gitignore`. Veröffentlichen lassen sich
die Skripte, die Zensus-Auszüge, die Validierungstabellen und die Abbildungen.

## Änderungen

- 17.12.2026, Korrektur nach Hinweis aus Thread C: `merkmale.py` kodiert jetzt wie
  `personen_skalen.csv` bzw. `01_survey_simulieren.py`:
  - `medikamente_vorrat` in den Tagesklassen des Fragebogens (VO04): 0 / 1,5 / 4,5 / 10 statt
    stetiger Gamma-Werte,
  - `medikamente_kuehl` = 15 % der Personen mit Medikamenten (vorher vom Spender, passte nicht
    zu `medikamente`),
  - `kanal_autoradio` je Haushalt aus dem Auto (90 %, ohne Auto 0),
  - `haushalt` = echte Haushaltsgröße, `wasser_liter` = Tage · 2 l · Haushaltsgröße,
    `bargeld` (Stufe) vom selben Haushaltsspender wie `bargeld_euro`.
  `pruefen.py` prüft die Kodierung aller gemeinsamen Spalten. Alle 40 Replikate sind neu
  geschrieben; die Validierungswerte sind unverändert (sie hängen nicht an diesen Merkmalen).
