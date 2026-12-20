#!/usr/bin/env bash
# Validierung (Punkte 4 und 5) in einem Rutsch. ALLE Modellwerte sind SIMULIERT.
# Aufruf aus dem Projektordner:  ./validierung/alle_validierung.sh          (voll, Bevölkerung)
#                                ./validierung/alle_validierung.sh --schnell (Rauchtest, Gitter)
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
if [[ "${1:-}" == "--schnell" ]]; then
  OPT="--gitter --schnell"
else
  OPT=""
fi
$PY validierung/01_muster_pruefen.py $OPT   # Muster/Ampel   (voll ca. 2–4 min)
$PY validierung/02_morris.py $OPT           # Morris         (voll ca. 5–10 min)
$PY validierung/03_sobol.py $OPT            # Sobol, braucht 02 (voll ca. 10–20 min)
$PY validierung/04_hysterese.py $OPT        # Puls-Test      (voll ca. 2–4 min)
