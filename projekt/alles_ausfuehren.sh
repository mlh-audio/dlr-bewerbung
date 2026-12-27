#!/bin/bash
# =============================================================================
# Gesamtlauf Version 2: Fragebogen -> Daten -> Auswertung -> synthetische Bevölkerung
#   -> Design A und Modul B (aus den versiegelten Hauptläufen ausgewertet) -> Knockouts
#   -> Kipppunkte, Resilienzkurve, Warnkette -> Bayes-Netz -> Muster M1–M11 -> Sensitivität
#   (Morris, Sobol) -> Power -> Karte -> Doku -> Zahlen der Projektseite
#
#   ./alles_ausfuehren.sh                 Version 2 komplett (ohne die versiegelten Hauptläufe)
#   ./alles_ausfuehren.sh --schnell       Rauchtest mit wenigen Läufen. Die rechnenden Schritte schreiben
#                                         *_rauchtest-Dateien und lassen die berichteten
#                                         Ergebnisse unverändert. Die Bevölkerung wird nur
#                                         gebaut, wenn sie fehlt. Ausnahme: Befragung (01, 02) und Karte
#                                         (F2–F4) schreiben ihre normalen Dateien neu.
#   ./alles_ausfuehren.sh --hauptlaeufe   rechnet zusätzlich die versiegelten Läufe neu
#                                         (Vorprüfung, Hauptlauf Design A, Pilot und Hauptlauf
#                                         Modul B; mehrere Stunden) und prüft, ob die neuen
#                                         Dateien Bit für Bit dem Siegel entsprechen.
#   ./alles_ausfuehren.sh --mit-v1        zusätzlich die Analysen von Version 1 (Szenario-
#                                         Leiter 03, Kipppunkte 05, Resilienz/BBK-Dosis 07,
#                                         Warnung 09, Lagebild 08, Web-Demo, Validierung V1).
#                                         Sie sind durch Version 2 ersetzt und nur zum Vergleich da.
#   Optionen lassen sich kombinieren, z. B. --schnell --mit-v1.
#
# Ohne --hauptlaeufe werden Design A und Modul B aus den eingecheckten, versiegelten Rohläufen
# ausgewertet (validierung/*_laeufe.csv.gz). Die Auswertungsskripte prüfen vorher den SHA-256.
#
# Synthetische Bevölkerung (bevoelkerung/): Das Modell rechnet mit 56.060 Agenten für
# Sankt Augustin. Deren Seed ist das Mikrozensus-Campus-File 2010. Es darf NICHT
# veröffentlicht werden (Lehrlizenz) und liegt nur lokal in bevoelkerung/rohdaten/campusfile/.
#   - Mit Campus-File: Seed aus dem Campus-File (wie in Report und README berichtet).
#   - Ohne Campus-File (z. B. frischer Klon): ein regelbasierter ERSATZ-SEED aus eigenen
#     Annahmen. Die Gruppen sind dann anders zusammengesetzt; die berichteten Zahlen lassen sich
#     damit nicht nachrechnen, nur die Logik lässt sich prüfen. Das Skript sagt deutlich, welcher Seed rechnet, und bricht
#     ab, statt still auf das alte 50×50-Gitter zurückzufallen.
#
# Nutzt immer das Python aus .venv, egal welches "python3" die Shell findet.
# set -e: bricht beim ersten Fehler ab, damit kein halber Stand übrig bleibt.
# =============================================================================
set -e
cd "$(dirname "$0")"
PY=".venv/bin/python"
[ -x "$PY" ] || PY="python3"

SCHNELL=""; HAUPTLAEUFE=""; MIT_V1=""
for arg in "$@"; do
  case "$arg" in
    --schnell)     SCHNELL="--schnell" ;;
    --hauptlaeufe) HAUPTLAEUFE="ja" ;;
    --mit-v1)      MIT_V1="ja" ;;
    *) echo "Unbekannte Option: $arg (erlaubt: --schnell, --hauptlaeufe, --mit-v1)"; exit 2 ;;
  esac
done
# Die Auswertung von Design A und Modul B liest die versiegelten Rohläufe. Nur wenn --schnell
# zusammen mit --hauptlaeufe neue Rauchtest-Läufe erzeugt, werden diese ausgewertet.
RAUCH=""; [ -n "$SCHNELL" ] && [ -n "$HAUPTLAEUFE" ] && RAUCH="--rauchtest"

START=$(date +%s)
schritt() { echo; echo "=== $1 ===   ($(( ($(date +%s) - START) / 60 )) min seit Start)"; }
# Skripte, an denen gerade noch gebaut wird: laufen, sobald die Datei da ist
falls_da() { local name="$1"; local datei="$2"; shift 2
  if [ -f "$datei" ]; then schritt "$name"; "$PY" "$datei" "$@"
  else echo; echo "=== $name: $datei fehlt noch, übersprungen ==="; fi; }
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
          "Ergebnisse weichen von den berichteten Zahlen ab; geprüft wird nur die Logik."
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
fi
# Merkmalsstand V2 (Pflegebedarf, Gruppen G1–G4) und soziales Netz: Version 2 rechnet nur damit.
# Beide Schritte lesen die Replikate aus B3 bzw. B3e; je Seed einige Minuten.
VOR="ersatz_"; [ -n "$CAMPUS" ] && VOR=""
V2SEED="ersatz"; [ -n "$CAMPUS" ] && V2SEED="beide"
if [ -n "$NEU_BAUEN" ] || [ ! -f "bevoelkerung/agenten/v2/${VOR}bevoelkerung_r20.csv.gz" ]; then
  schritt "B3m Merkmale V2 (Pflegebedarf, Gruppen)";     "$PY" bevoelkerung/06_merkmale_v2.py --seed "$V2SEED"
fi
if [ -n "$NEU_BAUEN" ] || [ ! -f "bevoelkerung/agenten/netz/${VOR}netz_r20.npz" ]; then
  schritt "B3n Soziales Netz";                           "$PY" bevoelkerung/netzwerk.py --seed "$V2SEED"
fi
if [ -n "$NEU_BAUEN" ]; then
  if [ -n "$CAMPUS" ]; then
    schritt "B4 Validierung der Bevölkerung (zurückgehaltene Zensus-Tabellen)"; "$PY" bevoelkerung/04_validierung.py
  else
    echo "(B4 Validierung übersprungen: 04_validierung.py vergleicht Campus-File- und Ersatz-Replikate und"
    echo " braucht beide. Das eingecheckte Ergebnis für beide Seeds steht in bevoelkerung/.)"
  fi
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
abm.bevoelkerung_aktivieren(**abm.faktoren_laden()[1]['bevoelkerung'])   # Stand V2: Merkmale und Netz
if abm.bevoelkerung_laden(1) is None:
    raise SystemExit('FEHLER: keine synthetische Bevölkerung – siehe bevoelkerung/README.md')
print('Es rechnet:', abm.bevoelkerung_beschreibung())
"

# --- Version 2: präregistrierte Hauptläufe (OSF kb58w, b6zva, 9xpf7) --------------------------
OSF_TEIL2="https://osf.io/b6zva/"
OSF_NACHTRAG_2B="https://osf.io/9xpf7/"
if [ -n "$HAUPTLAEUFE" ]; then
  hinweis "Versiegelte Läufe werden NEU gerechnet (mehrere Stunden)." \
          "Das alte Siegel wird vorher kopiert und danach mit dem neuen verglichen."
  KOPIE="validierung/_siegel_vorher_$(date +%Y%m%d_%H%M)"
  mkdir -p "$KOPIE"
  cp validierung/*_versiegelt$( [ -n "$SCHNELL" ] && echo _rauchtest ).sha256 "$KOPIE"/ 2>/dev/null || true
  schritt "H1 Vorprüfung Design A (versiegelt) $SCHNELL";  "$PY" validierung/05_vorpruefung_v2.py $SCHNELL
  schritt "H2 Hauptlauf Design A, 192 Zellen × 30 (versiegelt) $SCHNELL"; "$PY" validierung/06_hauptlauf_v2.py $SCHNELL
  schritt "H3 Pilot Modul B $SCHNELL";                      "$PY" validierung/08_modulb_pilot_v2.py $SCHNELL
  schritt "H4 Hauptlauf Modul B (versiegelt) $SCHNELL";     "$PY" validierung/09_modulb_hauptlauf_v2.py $SCHNELL
  schritt "H5 Neue Läufe gegen das alte Siegel prüfen"
  "$PY" - "$KOPIE" <<'PRUEFUNG'
import hashlib, sys
from pathlib import Path
fehler = 0
for siegel in sorted(Path(sys.argv[1]).glob("*.sha256")):
    for zeile in siegel.read_text(encoding="utf-8").splitlines():
        if not zeile.strip() or zeile.startswith("#"):
            continue
        soll, pfad = zeile.split()[:2]
        ist = hashlib.sha256(Path(pfad).read_bytes()).hexdigest() if Path(pfad).exists() else "fehlt"
        gleich = ist == soll
        fehler += not gleich
        print(("  gleich      " if gleich else "  ABWEICHUNG  ") + pfad)
print("Alle versiegelten Läufe reproduziert." if not fehler else f"{fehler} Datei(en) weichen ab.")
PRUEFUNG
fi
schritt "A  Auswertung Design A (Compound, H-A1/H-A2) $RAUCH"; "$PY" validierung/07_auswertung_v2.py --teil2 "$OSF_TEIL2" $RAUCH
schritt "B  Auswertung Modul B (Herdenschutz, H-B1–B5) $RAUCH"; "$PY" validierung/10_modulb_auswertung_v2.py --nachtrag "$OSF_NACHTRAG_2B" $RAUCH
schritt "Bk Modul B: Gerade gegen Knick (H-B2, Kreuzvalidierung)"; "$PY" validierung/14_modulb_linear_knick_v2.py
schritt "Az Zusatzauswertungen: Heime, isolierte Haushalte (Abweichungen 26, 27) $SCHNELL"; "$PY" validierung/15_zusatzlaeufe_v2.py $SCHNELL

# --- Version 2: Mechanismen, Kipppunkte, Lagebild ----------------------------------------------
schritt "11 Vergleichsbasis: Kennzahlen von Version 1 je Gruppe $SCHNELL"; "$PY" 11_v1_je_gruppe.py $SCHNELL
schritt "12 Knockouts der V2-Mechanismen, V2 gegen V1 $SCHNELL"; "$PY" 12_v2_knockout.py $SCHNELL
schritt "13 Kipppunkte, Überlastschwellen, Resilienzkurve (V2) $SCHNELL"; "$PY" 13_v2_kipppunkte.py $SCHNELL
schritt "14 Warnkette: warum M10 rot ist (V2) $SCHNELL";  "$PY" 14_v2_warnung.py $SCHNELL
schritt "15 Gegenrechnung: Einkauf für den Haushalt (V2) $SCHNELL"; "$PY" 15_v2_haushaltsvorrat.py $SCHNELL
schritt "10 Bayes-Netz für das Lagebild $SCHNELL";           "$PY" 10_bayes_netz.py $SCHNELL
schritt "8  Lagebild per Bayes-Update (V2) $SCHNELL";      "$PY" 08_lagebild_bayes.py $SCHNELL

# --- Version 2: Validierung (Muster M1–M11, Puls-Test, Sensitivität) ---------------------------
schritt "Va Muster M1–M11 auf Version 2 $SCHNELL";           "$PY" validierung/11_muster_v2.py $SCHNELL
schritt "Vb Puls-Test (Hysterese) auf Version 2 $SCHNELL";  "$PY" validierung/12_hysterese_v2.py $SCHNELL
schritt "Vc Hebel und Netz-Knockout je Gruppe (Präreg 7.3) $SCHNELL"; "$PY" validierung/13_hebel_knockouts_v2.py $SCHNELL
for LAGE in R0 alle_an; do
  schritt "Vd Morris-Screening, 24 Faktoren, Lage $LAGE $SCHNELL"; "$PY" validierung/02_morris.py --v2 --lage "$LAGE" $SCHNELL
  schritt "Ve Sobol, 5 wichtigste Faktoren, Lage $LAGE $SCHNELL";  "$PY" validierung/03_sobol.py --v2 --lage "$LAGE" $SCHNELL
done

# --- Unabhängig vom Modell: Power für die echte Befragung --------------------------------------
schritt "6  Power-Analyse $SCHNELL";                    "$PY" 06_power_analyse.py $SCHNELL

# --- Version 1 (nur mit --mit-v1): ersetzte Analysen, zum Vergleich ---------------------------
if [ -n "$MIT_V1" ]; then
  hinweis "Version 1: ersetzte Analysen (nur zum Vergleich, nicht die berichteten Ergebnisse)"
  schritt "3  V1: Monte Carlo, Szenario-Leiter";          "$PY" 03_simulation.py
  schritt "5  V1: Kapazität, Kipppunkte, Compound (2^4) $SCHNELL"; "$PY" 05_kipppunkte.py $SCHNELL
  schritt "7  V1: Abhängigkeiten, Verkehr, Resilienzkurve, BBK-Dosis"; "$PY" 07_abhaengigkeiten.py
  schritt "9  V1: Warnung, Reaktion, Regler (PADM/PMT) $SCHNELL"; "$PY" 09_warnung_padm.py $SCHNELL
  schritt "8b V1: Parameter + Lagebild in die Web-Demo einbetten"; "$PY" web/daten_einbetten.py
  schritt "V  V1: Validierung und Sensitivität $SCHNELL"; bash validierung/alle_validierung.sh $SCHNELL
fi

# Karte Sankt Augustin: 01_daten_holen.py braucht beim ersten Mal Internet und
# wird deshalb nur aufgerufen, wenn die Geodaten noch fehlen. Das Wegenetz
# (01b_wege_berechnen.py) holt 02 selbst nach, wenn daten/wege.json fehlt.
if [ ! -f st_augustin/daten/geodaten.json ]; then
  schritt "F1 Geodaten holen (Internet)";               "$PY" st_augustin/01_daten_holen.py
fi
schritt "F2 Räumliche Simulation Sankt Augustin";       "$PY" st_augustin/02_simulation_raeumlich.py
schritt "F3 Karte bauen";                               "$PY" st_augustin/03_karte_bauen.py
schritt "F4 Abbildungen Sankt Augustin";                "$PY" st_augustin/04_abbildungen.py

# Lauf-Manifest: Commit, Paketversionen, Bevölkerungs- und Mastquelle, Laufzeit
# Doku von Version 2: Annahmen-Register aus szenario.json erzeugen (Sekunden). Die Abbildung zu
# Design A liest die versiegelten Rohläufe des Hauptlaufs, die im Repository liegen.
schritt "E  Doku V2: Annahmen-Register, Abbildung Design A"; "$PY" report/skripte/register_v2.py
if [[ -f validierung/hauptlauf_v2_laeufe.csv.gz ]]; then
  "$PY" report/skripte/abbildung_v2_compound.py > /dev/null
else
  echo "   (Rohläufe Design A fehlen; Abbildung bleibt wie eingecheckt)"
fi
# Herdenschutz-Kurve aus Modul B: liest nur die eingecheckte Auswertung validierung/modulB/
"$PY" report/skripte/abbildung_v2_modulb.py > /dev/null
# Projektseite (docs/ im Repository): Kennzahlen aus den V2-Ergebnissen sammeln und prüfen, ob
# die Seite dieselben Zahlen zeigt. Rechnet nichts und baut die Seite nicht neu.
SEITE=""; [ -f ../docs/index.html ] && SEITE="--seite ../docs/index.html"
schritt "W  Kennzahlen der Projektseite (Version 2)";     "$PY" report/skripte/website_zahlen.py $SEITE
schritt "M  Lauf-Manifest schreiben";                    "$PY" lauf_manifest.py --start "$START" $SCHNELL

echo
echo "Fertig nach $(( ($(date +%s) - START) / 60 )) min. Grafiken: ergebnisse/, validierung/, st_augustin/ergebnisse/"
if [ -z "$CAMPUS" ]; then
  echo "ACHTUNG: gerechnet mit dem ERSATZ-SEED (kein Campus-File); Zahlen weichen vom Report ab, geprüft ist nur die Logik."
fi
echo "Projektseite: https://mlh-audio.github.io/dlr-bewerbung/ (im Repository ../docs/index.html)"
echo "Ältere Demos von Version 1: web/index.html und st_augustin/sankt_augustin_karte.html"
echo "Spiel: .venv/bin/python game/spiel.py   Regler: .venv/bin/python 04_interaktiv.py"
