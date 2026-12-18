"""
Erzeugt eine TEST-Exportdatei, wie sie später aus SoSci kommen soll
===================================================================

Zweck: Die Verknüpfung Survey ↔ Spiel (Teilnahmecode) testen, bevor es echte
Daten gibt. Für jede Bot-Sitzung in game/logs_test/ wird eine SIMULIERTE Person
aus daten/personen.csv gezogen, bekommt eine person-ID ab 1.000.000 (Bereich für
echte Befragte) und den Teilnahmecode der Sitzung. Die Spielangaben (Kinder, Auto,
Medikamente, Heizung) werden übernommen, damit der Abgleich stimmt.

Ergebnis: game/logs_test/personen_echt_test.csv
  = Spalten exakt wie daten/personen.csv + Spalte teilnahmecode am Ende
  (dasselbe Format, das survey/export/personen_echt.csv haben soll)

ALLE WERTE SIND SIMULIERT.
Aufruf: .venv/bin/python game/test_export_erzeugen.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).parent
PROJEKT = ORDNER.parent
TEST = ORDNER / "logs_test"

personen = pd.read_csv(PROJEKT / "daten" / "personen.csv")
rng = np.random.default_rng(0)
zeilen = []
for i, code_datei in enumerate(sorted(TEST.glob("sitzung_*_code.csv"))):
    code = pd.read_csv(code_datei, dtype={"teilnahmecode": str}).teilnahmecode.iloc[0]
    setup = pd.read_csv(str(code_datei).replace("_code.csv", "_setup.csv")).iloc[0]
    zeile = personen.iloc[rng.integers(len(personen))].copy()
    zeile["person"] = 1_000_000 + i
    for sp in ["kinder", "auto", "vorrat_tage", "medikamente", "heizung_ohne_strom", "kanal_batterieradio", "bargeld", "wasser_tage", "vorsorge_hausapotheke", "vorsorge_powerbank"]:
        zeile[sp] = setup[sp]
    zeile["teilnahmecode"] = code
    zeilen.append(zeile)
export = pd.DataFrame(zeilen)
export.to_csv(TEST / "personen_echt_test.csv", index=False)
print(f"{len(export)} Test-Personen mit Code in {TEST / 'personen_echt_test.csv'} (simuliert)")
