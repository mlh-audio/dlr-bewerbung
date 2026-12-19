# Schnittstelle Netz (Paket 2b) – Vorschlag Bevölkerung, 19.12.2026

Stand: Vorschlag zur Abstimmung mit C. Es ist noch nichts gebaut.

## Aufruf
`lade_fuer_abm(..., netz=False)` ist der Standard und bleibt bitgleich zu v1.0. `typen=False` ist ebenfalls Standard (LCA-Typ als Spalte).
Mit `netz=True` kommt `raum["netz"]` dazu. Er wird aus `agenten/netz/{,ersatz_}netz_rNN.npz` geladen (gitignored), für beide Seeds.

## raum["netz"]
| Schlüssel | Typ | Inhalt |
|---|---|---|
| `hh` | int32, n Personen | Haushaltsindex 0…H−1 (sortierte haushalt_id; GU-Bewohner je ein Knoten) |
| `N` | CSR H×H, float32, symmetrisch, keine Diagonale | Hausgemeinschaft Gewicht 1,0, sonstige Nachbarschaft 0,5 |
| `F` | CSR H×H | Familie in der Stadt, Gewicht 1,0 |
| `B` | CSR H×H | Bekannte, Gewicht 0,5 |
| `N_haus` | CSR H×H, 0/1 | Teilmenge von N: nur Hausgemeinschaft (für „persönlich, sofort“) |
| `abstand_F`, `abstand_B` | CSR mit gleicher Struktur wie F/B, Wert = Meter | Kanalbedingung: zu Fuß bis 1.000 m (Annahme), sonst Mobilfunk oder Auto |
| `P` | CSR H×K, 0/1 (bipartit) | Haushalt ↔ ambulanter Pflegedienst k |
| `D` | CSR H×G, 0/1 (bipartit) | Haushalt ↔ digitale Nachbarschaftsgruppe g |
| `verwandte_ausserhalb` | bool, H | Ziel für `gebiet_verlassen` |
| `isoliert` | bool, H | ohne F- und ohne B-Kante |
| `n_dienste`, `n_gruppen`, `version`, `seed_quelle` | int/str | Metadaten |

**Abweichung vom Wunsch:** P und D sind bipartit (H×K bzw. H×G) statt H×H.
- Ein Pflegedienst ist kein Haushalt. Projiziert auf H×H würden alle Klienten eines Dienstes untereinander verbunden, und das wären erfundene Kanten.
- Eine digitale Gruppe mit 50 Haushalten wäre als Clique rund 1.200 Kanten groß. Bipartit wirkt sie mit zwei dünnen Produkten: `x_gruppe = D.T @ x_hh`, dann `D @ x_gruppe`.

Ich liefere die Helfer `netzwerk.anteil(netz, schicht, maske_person)` und `netzwerk.haushalt_maske(netz, maske_person)`. Sie sind vektorisiert (scipy.sparse) und ohne Schleifen.

**Doppelzählung:** Jedes Haushaltspaar steht in genau einer der Schichten N/F/B, nach dem Vorrang F > N > B.

## Bildung (alle Größen sind Annahmen mit Spanne, Quellen „zu prüfen“, wo genannt)
- **Hausgemeinschaft:** Der Zensus-Gitterdatensatz hat bei uns keinen Gebäudetyp (nur Baujahr). Daher eine Näherung: Haushalte mit `stockwerk ≥ 1` derselben 100-m-Zelle werden in Pseudo-Gebäude zu je 6 Wohnungen (Spanne 3–12) gruppiert; innerhalb eines Gebäudes sind alle verbunden. `stockwerk = 0` gilt als Ein-/Zweifamilienhaus ohne Hausgemeinschaft. GU sind intern ein Gebäude.
  - Später besser: die Zensus-Tabelle Gebäude nach Zahl der Wohnungen im Gitter (Verfügbarkeit zu prüfen).
- **Nachbarschaft:** 4 Kontakte je Haushalt im Mittel (Spanne 2–8), Plan 4.1, unbelegt. Ziehung aus der eigenen Zelle und den 8 Nachbarzellen, Gewicht sinkt mit dem Zellabstand.
- **Familie:** Eltern ↔ erwachsene Kinder (Altersabstand 20–40 Jahre) und Geschwister, 0–3 Kanten in der Stadt.
  - `verwandte_ausserhalb` mit p = 0,7 (Spanne 0,5–0,9; Annahme; Hank 2007 / SHARE zu prüfen).
- **Bekannte:** 3 im Mittel (Spanne 1–6), Homophilie nach 10er-Altersgruppe, Distanzabfall P ∝ d^−α mit α = 1 (Spanne 0,5–2).
  - Quellen zu prüfen: McPherson et al. 2001; Lambiotte et al. 2008; DEAS für Größe nach Alter.
- **Isolation:** Ein Anteil der Haushalte bekommt keine F/B-Kanten. Er steigt mit Alter und Einpersonenhaushalt: allein ab 75 etwa 15 %, sonst etwa 5 % (Annahme, Spanne ×0,5–×2; DEAS zu prüfen).
- **Pflegedienste:** Kanten nur für Personen mit `pflegeart == 2` (ambulanter Dienst; r01: 770 Personen).
  - K = ceil(Klienten / 50) Dienste (Spanne 30–100 Klienten je Dienst; Annahme, Zahl der ambulanten Dienste je Klient aus der Pflegestatistik zu prüfen), also etwa 15.
  - Standorte sind unbekannt. Die Dienste werden als Cluster der Klienten gebildet (k-Means auf den Zellmittelpunkten), damit sie räumlich plausibel sind. Echte Standorte könnten später von F/KRITIS kommen. Kein Notstrom-/Spritmodell hier (gehört zu C).
- **Digitale Gruppen:** Eine Gruppe je Zone (23 Zonen). Mitglied sind Haushalte, in denen jemand `kanal_app` oder `kanal_social` hat, mit p = 0,2 (Spanne 0,05–0,4; Annahme, keine geprüfte Quelle). Wirkt nur mit Mobilfunk + Akku (Logik in C).

## LCA-Typen (typen_lca.py)
- Indikatoren: Altersgruppe, Haushaltstyp, allein, Kind unter 6, Auto, mobil eingeschränkt, Medikamente, Pflegebedarf, Heizung ohne Strom, Stockwerk ≥ 3. Bildung fehlt im Seed.
- EM für kategoriale LCA in numpy, weil StepMix nicht installiert ist. K = 2…8 nach BIC/Entropie/Mindestgröße.
- Öffentlich nur aggregiert. `typ` je Person bleibt lokal.

## Prüfungen und Kennzahlen
- Prüfungen: symmetrisch, keine Diagonale, keine Kante im Haushalt, Schichten disjunkt, Nullmodell (gradtreues Umverdrahten) erzeugbar, Seed fest.
- Kennzahlen: Grad je Schicht × Altersgruppe × G1–G4, Clustering, Isolierte, Anteil Kanten in derselben Zelle, Vergleich mit k = 8 aus V1.
- Erwartung: etwa 150–250 Tsd. Kanten, unter 5 MB je Replikat, wenige Sekunden je Replikat, 40 Replikate unter 10 min.
