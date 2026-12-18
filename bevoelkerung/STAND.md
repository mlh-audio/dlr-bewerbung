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
