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

## Version 2 (Paket 2a, 18./19.12.2026)

Alles Neue steht hinter **Schaltern**. Mit den Standardwerten liefert `lade_fuer_abm` Byte für
Byte dasselbe wie v1.0 (`v1_referenz.py`, auch in `pruefen.py`).

```python
agenten, raum = lade_fuer_abm(1, merkmale="v2", koordinaten="zelle", mast_quelle="emf_1km")  # V2-Hauptlauf
```

| Schalter | Werte (Standard zuerst) | Was er tut |
|---|---|---|
| `merkmale` | `v1` / `v2` | `v2` liest `agenten/v2/` (aus `06_merkmale_v2.py`): Pflegebedarf, Pflegeart, `pflege`-Fix, abhängige Merkmale, dazu die Gruppenspalten `g1` … `mitte` |
| `koordinaten` | `v1` / `zelle` | `zelle` repariert den V1-Fehler bei x/y (siehe unten) und ändert damit `raum["nachbarn"]` |
| `mast_quelle` | `schematisch` / `emf_1km` / `emf_punkte` | 38 gedachte Masten (V1), 22 Masten aus der EMF-Datenbank je 1-km-Zelle (öffentlich), Einzelstandorte (nur intern) – `masten.py` |
| `cache` | `True` / `False` | Nachbarn aus `daten/cache/` (Ergebnis identisch, geprüft) |

**Pflegebedarf (neu).** Bedingte Zuweisung nach Alter (5 Jahre) × Geschlecht × Wohnform aus der
Pflegestatistik 2025 (Destatis, Tabelle 22421-b02). Privathaushalt: zu Hause Versorgte /
(Bevölkerung − Heimbewohner); Gemeinschaftsunterkunft ab 65: 0,95 (Annahme: fast nur Heime).
Ergebnis über 20 Replikate (Campus-File-Seed): **8,0 %** der Bevölkerung, Destatis-Quoten auf die
Altersstruktur der Synthese gerechnet 8,0 %. Alle 153 Zellen Alter × Geschlecht × Wohnform (beide
Seeds) liegen im Prüfrahmen (`daten/validierung_pflege.csv`, `ergebnisse/validierung_pflege.png`).
Prüfregel: höchstens max(2 Pp, z\* SE) vom Zielwert; z\* ≈ 3,6 ist die Bonferroni-Grenze für 153
Zellen. Der Plan sah 3 SE vor; das schlägt bei 153 Zellen schon durch Zufall an (eine Zelle:
Ersatz-Seed, Jungen 10–14 in GU, n ≈ 41, +2,6 Pp = 3,3 SE). Die Zelle wird weiter gemeldet.

**`pflege`-Fix.** `pflege` ist Pflege*verantwortung* (Item MA11), nicht Pflegebedarf. In V1 war sie
ab 80 immer 0 (dünne Spenderschicht). V2: In Haushalten mit Pflegebedarf pflegt mit p = 0,8 ein
anderes Mitglied (Vorrang Partner/in); der Rest über eine Grundquote, sodass die Zahl Pflegender
unter Erwachsenen genau wie in V1 bleibt. Ab 80 jetzt etwa 9 %.

**Abhängige Merkmale** bei Pflegebedarf: `mobil_eingeschraenkt` 0,8, `medikamente` 0,9,
`strom_geraet` 0,1; Allein lebende Pflegebedürftige verlieren ihr Auto mit p = 0,5, und gleich viele
autolose Haushalte ohne Pflegebedarf bekommen eines (Autoanteil der Privathaushalte exakt wie V1).
**Abweichung vom Plan:** Der Hot-Deck-Spender wird dabei nicht neu gezogen, damit Zeile i in V1 und
V2 dieselbe Person mit denselben Einstellungen bleibt (gepaarte Vergleiche).

**Gruppen** (`gruppen(personen)`, `lade_gruppen(replikat)`; vorab festgelegt). Mittel [Min; Max] über
20 Replikate, Campus-File-Seed, 56.060 Personen:

| Gruppe | Definition | Personen | Anteil |
|---|---|---|---|
| G1 | allein lebend ab 75 im **Privathaushalt** (Entscheidung Marvin 17.12.: GU-Bewohner gehören fachlich zu G2) | 2.800 [2.705; 2.897] | 5,0 % |
| G1 inkl. GU | nur Sensitivität (alte Definition) | 3.326 [3.226; 3.422] | 5,9 % |
| G2 | Pflegebedarf | 4.468 [4.383; 4.550] | 8,0 % |
| G3 | Haushalt ohne Auto | 9.582 [9.420; 9.823] | 17,1 % |
| G4 | Haushalt mit Kind unter 6 | 8.564 [8.290; 8.854] | 15,3 % |
| Mitte | in keiner Gruppe | 35.610 [35.390; 35.928] | 63,5 % |

Gruppen überlappen: G1 ∩ G2 = 1.235 Personen (44 % von G1). Je Replikat: `daten/gruppen_groessen.csv`.

**Masten aus der EMF-Datenbank.** Im ABM (R0, 5 gepaarte Läufe, `abm.py` unverändert) ändern 22
statt 38 Masten fast nichts: Versorgungsverlust 16,61 h statt 16,73 h (gepaarte Differenz
−0,13 h [−0,48; +0,05]), Schutzverlust +0,03 h, Anteil ≥ 12 h unversorgt +0,1 Pp, gewarnt nach 24 h
94,7 % statt 95,5 %. Mit Redundanz (ein Modellmast fällt erst aus, wenn alle seine Standorte
ausfallen): −0,15 h, gewarnt 96,6 %. Die Gruppen reagieren gleich (`daten/masten_abm_*.csv`).
Mit 5 Läufen ist das nur eine Sensitivitätsprüfung.

**Laufzeiten** (Mac, je Replikat; `daten/laufzeit_profil.csv`): 06 Merkmale V2 6,6 s (40 Replikate
263 s); CSV lesen 0,25 s; Nachbarn neu 0,92 s (V1-Koordinaten) bzw. 0,11 s (Zell-Koordinaten);
`lade_fuer_abm` V1-Standard 1,21 s ohne / 0,30 s mit Cache, V2-Hauptlauf 0,45 s / 0,35 s;
`gruppen()` und Mastzuordnung unter 0,1 s; ein ABM-Lauf (56.060 Agenten, R0) 2,5 s.

**Bekannte Fehler V1.** (1) x/y in den Agentendateien sind mit 4 gültigen Stellen gespeichert
(`%.4g`). Es bleiben 63 Punkte auf einem 1-km-Raster. Die mittlere Distanz zu den 8 Nachbarn ist
deshalb 428 m statt 17 m. Korrektur: `koordinaten="zelle"`. (2) `pflege` ab 80 immer 0 (oben).
(3) Der Ersatz-Seed hat zu viele sehr Alte (95+: 1.268 statt 142 Personen wie beim Campus-Seed).
Darum liegt sein Pflegebedarf bei 9,6 %. Er dient nur zum Vergleich.

## Paket 2b: soziales Netz und LCA-Typen (19.12.2026)

```python
agenten, raum = lade_fuer_abm(1, merkmale="v2", koordinaten="zelle", mast_quelle="emf_1km",
                              netz=True, typen=True)
raum["netz"]["N"]       # Nachbarschaft, CSR Haushalt × Haushalt
netzwerk.anteil(raum["netz"], "N", agenten.los.to_numpy())   # Anteil Kontakte, die los sind
```

`netz=False` und `typen=False` sind Standard. Damit bleibt alles bitgleich zu v1.0.
Die Schnittstelle ist mit C abgestimmt (`netz_schnittstelle.md`), die Annahmen stehen in `netz_annahmen.json`.

**Netz** (`netzwerk.py`, Knoten = Haushalte, Personen erben die Kanten):

| Schicht | Inhalt | Gewicht |
|---|---|---|
| `N` | Hausgemeinschaft + nahe Nachbarn | 1,0 / 0,5 |
| `N_haus` | nur die Hausgemeinschaft | – |
| `F` | Familie in der Stadt | 1,0 |
| `B` | Bekannte | 0,5 |
| `P` | Haushalt × ambulanter Pflegedienst (bipartit) | – |
| `D` | Haushalt × digitale Gruppe (bipartit) | – |

Jedes Paar steht nur in einer der Schichten F, N, B (Vorrang F > N > B). Dazu kommen:
- `abstand_F`, `abstand_B` in Metern (für den Kanal: zu Fuß bis 1 km),
- `verwandte_ausserhalb` und `isoliert` je Haushalt,
- `dienste` (Pflegedienste mit x, y, Klienten),
- die Hilfsfunktionen `haushalt_maske()`, `anteil()`, `projiziere()` und `nullmodell()`.

Die Hausgemeinschaft ist eine Näherung: Pseudo-Gebäude zu 6 Wohnungen je 100-m-Zelle für Stockwerk ≥ 1. Unsere Zensus-Gitterdaten haben keinen Gebäudetyp.
Alle Größen sind Annahmen mit Spanne.

Kennzahlen (Campus-Seed, Mittel über 20 Replikate; `daten/netz_kennzahlen*.csv`):
- 27.819 Haushalte.
- Kanten je Schicht: N 97.933 (davon Hausgemeinschaft 45.987), F 13.926, B 38.715.
- Grad je Haushalt: N 7,0, F 1,0, B 2,8.
- Clustering: N 0,28, B 0,00, zusammen 0,13.
- 8,5 % der Haushalte sind isoliert (ohne F und B).
- 61 % der N-Kanten liegen in derselben 100-m-Zelle.
- Median-Abstand: Familie 2,5 km, Bekannte 1,4 km.
- 16 Pflegedienste.
- 1,7 MB je Netzdatei; Bauen 0,7 s je Replikat (40 Netze 34 s).

Zum Vergleich V1: Die k = 8 nächsten Personen liegen im Mittel in 4,5 verschiedenen Haushalten.

Je Gruppe (mittlerer Grad je Person; Spanne über die Replikate in `daten/netz_kennzahlen_gruppen.csv`):

| Gruppe | N | davon Haus | F | B | isoliert | bei Pflegedienst | in digitaler Gruppe |
|---|---|---|---|---|---|---|---|
| Stadt | 7,0 | 3,1 | 0,99 | 2,8 | 7,7 % | 2,3 % | 16,9 % |
| G1 | 6,6 | 3,2 | 1,15 | 2,4 | 16,1 % | 12,4 % | 5,1 % |
| G2 | 7,6 | 3,9 | 1,19 | 2,7 | 9,3 % | 18,9 % | 10,3 % |
| G3 | 7,5 | 3,8 | 1,04 | 2,7 | 9,2 % | 4,3 % | 13,5 % |
| G4 | 7,1 | 2,9 | 0,90 | 2,8 | 7,2 % | 0,3 % | 19,1 % |
| Mitte | 6,9 | 2,9 | 0,98 | 2,8 | 7,2 % | 1,1 % | 17,8 % |

Dass G1 öfter isoliert ist, steckt in der Annahme selbst (15 % statt 5–8 %) und ist kein Befund.

**Nachtrag nach dem Review 2b (P1-b).** Isolierte Haushalte hatten bisher trotzdem alle
Nachbarschaftskontakte. Dafür gibt es zwei neue Schalter in `lade_fuer_abm` (beide nur mit `netz=True`):

- `n_isoliert`: Faktor auf die N- und N_haus-Gewichte aller Kanten isolierter Haushalte.
  - Standard 1,0 (Netz wie gebaut). Bei 0 entfallen die Kanten ganz.
  - Vorschlag für V2: 0,25, Spanne 0–0,5. Das ist eine Annahme; die Begründung steht in `netz_annahmen.json`.
- `n_alter`: Standard `"flach"`. Mit `"abgestuft"` werden Nachbarschaftskanten außerhalb des Hauses
  ab 75 bzw. 85 Jahren ausgedünnt (Faktor 0,75 bzw. 0,5).
  - Nur als Sensitivität, weil Cornwell, Laumann & Schumm (2008) bei Älteren eher mehr Kontakt zu
    Nachbarn finden (laut Abstract).

Kennzahlen je Gruppe und Variante: `daten/netz_kennzahlen_n_isoliert.csv`.

**LCA-Typen** (`typen_lca.py`, eigenes EM, 9 kategoriale Indikatoren). Die Regel wurde vorab festgelegt:
- gewählt wird der kleinste BIC unter K = 1 … 8,
- dabei muss die kleinste Klasse ≥ 3 % und die Entropie ≥ 0,70 sein.

Ergebnis: K = 8 (Campus) bzw. 7 (Ersatz). Der BIC sinkt bei 56.060 Personen bis an den Rand des Suchbereichs. K = 8 ist also durch den Bereich begrenzt und nicht durch ein Minimum belegt. Die Typen dienen nur der Datenreduktion für Auswertung und Karte.
Die Replikate 2–20 werden mit den Parametern von Replikat 1 klassifiziert. Die Anteile schwanken höchstens um 2 Pp.
Öffentlich sind nur `daten/typen_lca_*.csv`.

Quellen (DOI über OpenAlex geprüft, 19.12.2026; Größen daraus nicht übernommen, nur Ideen):
- Guarino et al. (2021), https://doi.org/10.1007/978-3-030-77967-2_23
- McPherson, Smith-Lovin & Cook (2001), https://doi.org/10.1146/annurev.soc.27.1.415
- Lambiotte et al. (2008), https://doi.org/10.1016/j.physa.2008.05.014
- Backstrom, Sun & Marlow (2010), https://doi.org/10.1145/1772690.1772698
- Hank (2007), https://doi.org/10.1111/j.1741-3737.2006.00351.x
- Centola & Macy (2007), https://doi.org/10.1086/521848
- Nylund, Asparouhov & Muthén (2007), https://doi.org/10.1080/10705510701575396
- Nylund-Gibson & Choi (2018), https://doi.org/10.1037/tps0000176

Noch zu prüfen: DEAS-Werte zu Netzgröße und Isolation, Klienten je ambulantem Dienst.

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
- Funkzelle = 1-km-Zelle (V1) bzw. nächster EMF-Mast (V2; keine Sektoren, keine Masten außerhalb
  der Stadt), Nachbarschaft = räumlich nächste 8: beides vereinfacht.
- Pflegebedarf nach Bundeswerten (NRW liegt höher; Faktor 1,14 als Sensitivität), ohne Pflegegrad;
  GU ab 65 = Heim ist eine Annahme.
- Geheimhaltung (Cell-Key-Methode, „–“) verzerrt kleine Kategorien; wir behandeln „–“ als 0
  und skalieren auf die Zonensumme.

## Quellen und Lizenzen

- Pflegestatistik 2025, Statistisches Bundesamt (Destatis), Tabelle 22421-b02,
  https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Gesundheit/Pflege/Publikationen/Downloads-Pflege/statistischer-bericht-pflege-deutschlandergebnisse-5224001259005.xlsx
  (Abruf 18.12.2026), Datenlizenz Deutschland – Namensnennung 2.0.
- Mobilfunkstandorte: Bundesnetzagentur, EMF-Datenbank,
  https://www.bundesnetzagentur.de/DE/Vportal/TK/Funktechnik/EMF/start.html (Abruf 18.12.2026);
  veröffentlicht wird nur die eigene Zählung je 1-km-Zelle (`daten/masten_1km.csv`), nie die Punktliste.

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
