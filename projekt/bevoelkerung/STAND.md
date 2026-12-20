# PAKET 2b, Teil Bevölkerung – Stand 19.12.2026, ca. 22:40 – FERTIG (Netz + Typen)

- Neu: netzwerk.py, netz_annahmen.json, netz_schnittstelle.md (mit C abgestimmt: P/D bipartit, Dienste-Tabelle), typen_lca.py.
- bevoelkerung.py: lade_fuer_abm(..., netz=False, typen=False); Standard bitgleich v1.0 (geprüft).
- 40 Netze (agenten/netz/, 34 s) und 40 Typdateien (agenten/typen/, LCA 2:14 min) gerechnet; lokal, gitignored.
- pruefen.py Punkte 13–14 grün. Kennzahlen: daten/netz_kennzahlen*.csv, daten/typen_lca_*.csv; README Abschnitt „Paket 2b“.
- Nachtrag Review P1-b: Schalter n_isoliert (Vorschlag 0,25) und n_alter ('abgestuft' nur Sensitivität), Prüfpunkt in 13, daten/netz_kennzahlen_n_isoliert.csv.
- Offen: Nullmodell-Läufe im ABM (C), DEAS-Abgleich (Werte zu prüfen), Netzwerk-Items aus dem Fragebogen (Methodik).

---

# PAKET 2a (V2), Teil Bevölkerung – Stand 19.12.2026, ca. 22:00 – FERTIG

Zweig v2, nichts committet, nichts gepusht. `pruefen.py` bestanden (Prüfpunkte 1–12), V1-Gleichheit bestanden.

## Erledigt (getestet)
- `v1_referenz.py` + `daten/v1_referenz_hash.json`: lade_fuer_abm mit Standardwerten bitgleich v1.0;
  SHA-256 aller 40 V1-Agentendateien unverändert. Läuft jetzt auch in `pruefen.py` (Punkt 7).
- `masten.py`: schematisch 38 / emf_1km 22 (Summe 40) / emf_punkte (nur intern), Voronoi über
  den 100-m-Zellmittelpunkt. `daten/masten_1km.csv` öffentlich (nur 1-km-Zellen).
- `bevoelkerung.py`: Schalter merkmale, koordinaten, mast_quelle, mast_nur_belegt, cache;
  gruppen() (g1 = allein ab 75 im Privathaushalt, g1_inkl_gu Sensitivität, g2–g4, mitte),
  lade_gruppen(), nachbarn_mit_cache(). Docstring-Kopf nachgetragen.
- `pflegestatistik.py` → `daten/pflegestatistik_2025.csv` (Destatis 22421-b02).
- `06_merkmale_v2.py`: alle 40 Replikate in agenten/v2/ (263 s, 6,6 s je Replikat).
  Campus: Pflegebedarf 8,0 % (4.383–4.550 Personen), pflege ab 80 ≈ 9 %. Ersatz: 9,6 % (zu viele 95+).
- `pruefen.py`: neue Prüfpunkte 7–12 (V1-Gleichheit, V2-Dateien gepaart und konsistent,
  Pflegequote je Alter × Geschlecht × Wohnform, Gruppen, Masten, Cache).
- `04_validierung.py --teil v2` (einzeln: pflege, gruppen, masten, laufzeit):
  daten/validierung_pflege.csv + ergebnisse/validierung_pflege.png; daten/gruppen_groessen*.csv;
  daten/masten_abm_vergleich.csv + masten_abm_gruppen.csv (5 gepaarte R0-Läufe je Variante);
  daten/laufzeit_profil.csv. Zensusvergleich (--teil zensus) nicht neu gerechnet (unverändert).
- README Abschnitt „Version 2“, merkmale_annahmen.json (v2_gruppen, v2_pruefung_pflegequote).

## Abweichungen vom Plan
- Pflege-Prüfung: Abbruchgrenze max(2 Pp, Bonferroni-z* SE ≈ 3,6 SE) statt 3 SE (153 Zellen);
  eine Zelle über 3 SE (Ersatz, GU, Jungen 10–14, n ≈ 41) wird gemeldet.
- Auto-Anpassung ohne neuen Hot-Deck-Spender (Paarung V1/V2 bleibt).

## Offen
- Paket 2b: LCA-Typen, Netz (netz_rXX.npz), lade_fuer_abm(..., netz=).
- Ersatz-Seed: Altersverteilung 80+ prüfen (zu viele 95+), falls er je mehr als Vergleich sein soll.
- Quellen Ye et al. 2009, Lovelace & Ballas 2013, Knudsen & Fotheringham 1986, Campus-File-DOI: zu prüfen.

---

# Stand Synthetische Bevölkerung (bevoelkerung/), 17.12.2026, ca. 21:40

Auftrag: synthetische Bevölkerung von Sankt Augustin 1:1 (56.060 Ew., Zensus-2022-Gitter) für
das ABM, Seed Mikrozensus-Campus-File 2010, IPU. Besitz: nur `bevoelkerung/`. abm.py,
alles_ausfuehren.sh, st_augustin/ usw. unverändert.

## Fertig und getestet (alles gelaufen, pruefen.py bestanden)
- 01 Zensus (34 s), 02 Seed mit **echtem Campus-File** (rohdaten/campusfile/mz2010_cf.dta,
  Zuordnung in campusfile_zuordnung.json, 8.811 HH West + 267 GU, Startgewicht ef952) und
  immer zusätzlich Ersatz-Seed (daten/seed_ersatz_*.csv).
- 03 IPU: 20 Replikate Campus (agenten/bevoelkerung_rNN.csv.gz) und 20 Ersatz
  (agenten/ersatz_bevoelkerung_rNN.csv.gz, `--seed ersatz`), je ~115 s.
- 04 Validierung: held-out Familienstand Stadt SRMSE 0,087 (Campus) vs. 0,237 (Ersatz),
  Lebensform 0,051 vs. 0,181; Zellebene 0,2–0,9 bei beiden.
- bevoelkerung.py: lade_bevoelkerung, lade_fuer_abm(replikat=1, k=8) -> (agenten, raum).
- 05 ABM-Lauf 56.060 Agenten: simuliere 2,2–2,8 s, 513–607 MB (daten/abm_lauf.json).
- Korrektur merkmale.py (Thread C): medikamente_vorrat in Tagesklassen, medikamente_kuehl, kanal_autoradio, haushalt/wasser_liter/bargeld konsistent; pruefen.py prüft Kodierung.
- README.md, .gitignore, pruefen.py.

## Offen / Ideen
- Nicht in alles_ausfuehren.sh eingebunden (nicht mein Besitz) – Vorschlag: 02–05 + pruefen.
- Karte (st_augustin/) könnte lade_bevoelkerung() nutzen (Thread F).
- Familienstand/Lebensform optional mitfitten; Mast-Standorte statt 1-km-Zellen.
- Quellenangaben Ye et al. 2009, Lovelace & Ballas 2013, Knudsen & Fotheringham 1986,
  Campus-File-DOI: zu prüfen.
