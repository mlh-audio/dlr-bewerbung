#!/bin/bash
# =============================================================================
# Gesamtlauf (Version 1): Fragebogen -> Daten -> Auswertung -> synthetische
#   Bevölkerung -> Simulation -> Kapazität und Compound -> Warnung (PADM)
#   -> Lagebild, Bayes-Netz -> Power -> Validierung -> Karte -> Website-Zahlen
#
#   ./alles_ausfuehren.sh            kompletter Lauf (Laufzeit siehe README, Abschnitt
#                                    "Starten"; Validierung und Karte brauchen am längsten)
#   ./alles_ausfuehren.sh --schnell  Rauchtest: Kipppunkte, Warnung, Lagebild, Bayes-Netz,
#                                    Power und Validierung mit weniger Läufen. Diese Schritte
#                                    schreiben *_rauchtest-Dateien bzw. rechnen auf dem Gitter
#                                    und lassen die "richtigen" Grafiken unverändert.
#                                    Die Bevölkerung wird nur gebaut, wenn sie fehlt.
#
# Synthetische Bevölkerung (bevoelkerung/): Das Modell rechnet mit 56.060 Agenten für
# Sankt Augustin. Deren Seed ist das Mikrozensus-Campus-File 2010. Es darf NICHT
# veröffentlicht werden (Lehrlizenz) und liegt nur lokal in bevoelkerung/rohdaten/campusfile/.
#   - Mit Campus-File: Seed aus dem Campus-File (wie in Report und README berichtet).
#   - Ohne Campus-File (z. B. frischer Klon): ein regelbasierter ERSATZ-SEED aus eigenen
#     Annahmen. Die Kernzahlen weichen dann um etwa 1 Prozentpunkt ab (report/gesamtcheck_v2.md),
#     die Aussagen bleiben gleich. Das Skript sagt deutlich, welcher Seed rechnet, und bricht
#     ab, statt still auf das alte 50×50-Gitter zurückzufallen.
#
# Nutzt immer das Python aus .venv, egal welches "python3" die Shell findet.
# set -e: bricht beim ersten Fehler ab, damit kein halber Stand übrig bleibt.
# =============================================================================
set -e
cd "$(dirname "$0")"
PY=".venv/bin/python"
[ -x "$PY" ] || PY="python3"

SCHNELL=""
[ "$1" = "--schnell" ] && SCHNELL="--schnell"

START=$(date +%s)
schritt() { echo; echo "=== $1 ===   ($(( ($(date +%s) - START) / 60 )) min seit Start)"; }
hinweis() { echo; echo "############################################################"; echo "# $1"; [ -n "$2" ] && echo "# $2"; echo "############################################################"; }

# Fragebogen-Text (survey/fragebogen.md) aus derselben Quelle wie das SoSci-XML
# neu erzeugen, damit Text und Erhebung wortgleich bleiben
schritt "0  Fragebogen aus sosci_fragen.py erzeugen";   "$PY" survey/fragebogen_erzeugen.py
schritt "0b Grafik Theoretischer Rahmen (PMT/PADM)";    "$PY" report/theorie_grafik.py
schritt "1  Befragung + Serious-Game-Log simulieren";   "$PY" 01_survey_simulieren.py
schritt "2  Statistische Auswertung -> parameter.json"; "$PY" 02_auswertung.py
schritt "2c Codebook gegen Modellparameter prüfen";     "$PY" survey/codebook_pruefen.py

# --- Synthetische Bevölkerung (bevoelkerung/) -------------------------------------------
# B1 braucht beim ersten Mal Internet (Zensus-Download) und läuft nur, wenn die Zensus-
# Zellen fehlen. B3 rechnet 20 Replikate je Seed (je etwa 2 min).
CAMPUS=""
ls bevoelkerung/rohdaten/campusfile/*.dta >/dev/null 2>&1 && CAMPUS="ja"
if [ -n "$CAMPUS" ]; then
  hinweis "Bevölkerung: Seed aus dem Mikrozensus-Campus-File 2010 (lokal, nicht veröffentlicht)"
else
  hinweis "Bevölkerung: KEIN Campus-File gefunden -> ERSATZ-SEED (eigene Annahmen)." \
          "Ergebnisse weichen um etwa 1 Prozentpunkt von den berichteten Zahlen ab."
fi
if [ ! -f bevoelkerung/daten/zellen_zonen.csv ]; then
  schritt "B1 Zensus 2022 holen (Internet)";             "$PY" bevoelkerung/01_zensus_holen.py
fi
NEU_BAUEN="ja"
if [ -n "$SCHNELL" ] && ls bevoelkerung/agenten/*bevoelkerung_r01.csv.gz >/dev/null 2>&1; then
  NEU_BAUEN=""
  echo "(--schnell: vorhandene Bevölkerung wird genutzt, B2–B4 übersprungen)"
fi
if [ -n "$NEU_BAUEN" ]; then
  if [ -n "$CAMPUS" ]; then
    schritt "B2 Seed aus dem Campus-File (+ Ersatz-Seed zum Vergleich)"; "$PY" bevoelkerung/02_seed_campusfile.py
    schritt "B3 IPU-Synthese, 20 Replikate (Campus-File)";              "$PY" bevoelkerung/03_ipu_synthese.py
  else
    schritt "B2 Ersatz-Seed (ohne Campus-File)";                         "$PY" bevoelkerung/02_seed_campusfile.py --ersatz
  fi
  schritt "B3e IPU-Synthese, 20 Replikate (Ersatz-Seed)";               "$PY" bevoelkerung/03_ipu_synthese.py --seed ersatz
  schritt "B4 Validierung der Bevölkerung (zurückgehaltene Zensus-Tabellen)"; "$PY" bevoelkerung/04_validierung.py
fi
if [ -n "$CAMPUS" ]; then
  schritt "B5 Selbsttest der Bevölkerung";              "$PY" bevoelkerung/pruefen.py
else
  echo "(B5 Selbsttest übersprungen: bevoelkerung/pruefen.py prüft die Campus-File-Replikate)"
fi
# Kein stiller Rückfall auf das Gitter: Lässt sich keine Bevölkerung laden, hier abbrechen.
schritt "B6 Welche Bevölkerung rechnet?"
"$PY" -W error::UserWarning -c "
import abm
abm.bevoelkerung_aktivieren()
if abm.bevoelkerung_laden(1) is None:
    raise SystemExit('FEHLER: keine synthetische Bevölkerung – siehe bevoelkerung/README.md')
print('Es rechnet:', abm.bevoelkerung_beschreibung())
"

# --- Modell und Auswertungen (03, 05, 07, 09 nutzen die Bevölkerung) ---------------------
schritt "3  Monte Carlo, Engpässe, Szenarien";          "$PY" 03_simulation.py
schritt "5  Kapazität, Kipppunkte, Compound (2^4) $SCHNELL"; "$PY" 05_kipppunkte.py $SCHNELL
schritt "7  Abhängigkeiten, Verkehr, Resilienzkurve, BBK-Dosis"; "$PY" 07_abhaengigkeiten.py
schritt "9  Warnung, Reaktion, Regler (PADM/PMT) $SCHNELL"; "$PY" 09_warnung_padm.py $SCHNELL
schritt "8  Lagebild per Bayes-Update $SCHNELL";        "$PY" 08_lagebild_bayes.py $SCHNELL
schritt "10 Bayes-Netz für das Lagebild $SCHNELL";      "$PY" 10_bayes_netz.py $SCHNELL
schritt "8b Parameter + Lagebild in die Web-Demo einbetten"; "$PY" web/daten_einbetten.py
schritt "6  Power-Analyse $SCHNELL";                    "$PY" 06_power_analyse.py $SCHNELL

# --- Validierung: präregistrierte Muster, Morris, Sobol, Puls-Test -----------------------
schritt "V  Validierung und Sensitivität $SCHNELL";      bash validierung/alle_validierung.sh $SCHNELL

# Karte Sankt Augustin: 01_daten_holen.py braucht beim ersten Mal Internet und
# wird deshalb nur aufgerufen, wenn die Geodaten noch fehlen. Das Wegenetz
# (01b_wege_berechnen.py) holt 02 selbst nach, wenn daten/wege.json fehlt.
if [ ! -f st_augustin/daten/geodaten.json ]; then
  schritt "F1 Geodaten holen (Internet)";               "$PY" st_augustin/01_daten_holen.py
fi
schritt "F2 Räumliche Simulation Sankt Augustin";       "$PY" st_augustin/02_simulation_raeumlich.py
schritt "F3 Karte bauen";                               "$PY" st_augustin/03_karte_bauen.py
schritt "F4 Abbildungen Sankt Augustin";                "$PY" st_augustin/04_abbildungen.py

# Website (site/, Quarto): übernimmt nur fertige Zahlen und Grafiken, rechnet nichts
schritt "W  Zahlen und Grafiken für die Website";       "$PY" site/zahlen_holen.py

# Lauf-Manifest: Commit, Paketversionen, Bevölkerungs- und Mastquelle, Laufzeit
# Doku von Version 2: Annahmen-Register aus szenario.json erzeugen (Sekunden). Die Abbildung zu
# Design A liest die versiegelten Rohläufe des Hauptlaufs; die liegen nicht im Repository
# (gitignored) und werden hier nur gelesen, wenn es sie gibt.
schritt "E  Doku V2: Annahmen-Register, Abbildung Design A"; "$PY" report/skripte/register_v2.py
if [[ -f validierung/hauptlauf_v2_laeufe.csv.gz ]]; then
  "$PY" report/skripte/abbildung_v2_compound.py > /dev/null
else
  echo "   (Rohläufe Design A fehlen; Abbildung bleibt wie eingecheckt)"
fi
# Herdenschutz-Kurve aus Modul B: liest nur die eingecheckte Auswertung validierung/modulB/
"$PY" report/skripte/abbildung_v2_modulb.py > /dev/null
schritt "M  Lauf-Manifest schreiben";                    "$PY" lauf_manifest.py --start "$START" $SCHNELL

echo
echo "Fertig nach $(( ($(date +%s) - START) / 60 )) min. Grafiken: ergebnisse/, validierung/, st_augustin/ergebnisse/"
if [ -z "$CAMPUS" ]; then
  echo "ACHTUNG: gerechnet mit dem ERSATZ-SEED (kein Campus-File); Zahlen weichen leicht vom Report ab."
fi
echo "Demos (Doppelklick): web/index.html und st_augustin/sankt_augustin_karte.html"
echo "Spiel: .venv/bin/python game/spiel.py   Regler: .venv/bin/python 04_interaktiv.py"
