#!/bin/zsh
# Baut das APA-7-Muster (apa_muster.md) zu Word. Aufruf aus beliebigem Ordner.
# Reihenfolge der Filter ist wichtig:
#   1. apa7.lua          – Tabellen/Abbildungen nummerieren, Run-in-Überschriften
#   2. --citeproc        – Zitate und Literaturverzeichnis mit apa.csl
#   3. apa7_narrativ.lua – "&" → "and"/"und" in narrativen Zitaten
set -e
cd "$(dirname "$0")"
PANDOC=../../.venv/lib/python3.10/site-packages/pypandoc/files/pandoc
$PANDOC apa_muster.md \
  --lua-filter apa7.lua --citeproc --lua-filter apa7_narrativ.lua \
  --reference-doc reference.docx \
  --figure-caption-position=above --table-caption-position=above \
  -o apa_muster.docx
echo "fertig: $(pwd)/apa_muster.docx"
