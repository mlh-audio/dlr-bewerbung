"""
Prüft, ob Spiel-Logs gültig sind und mit dem Online-Survey verknüpft werden können
=================================================================================

Aufruf:
    .venv/bin/python game/pruefe_logs.py                         # prüft game/logs/
    .venv/bin/python game/pruefe_logs.py game/logs_test
    .venv/bin/python game/pruefe_logs.py game/logs EXPORT.csv    # zusätzlich: Codes im Survey-Export?
    (Standard-Export, falls vorhanden: survey/export/personen_echt.csv)

Geprüft wird pro Sitzung:
  1. game_long: Spalten EXAKT wie daten/game_long.csv
  2. Stunden lückenlos ab 1, höchstens 72; warnung/handeln 0/1; nachbarn 0–1; Reaktionszeit > 0
  3. Struktur „bis zur ersten Handlung“: handeln = 1 höchstens einmal und nur in der letzten Zeile
  4. aktion leer genau dann, wenn handeln = 0, sonst eine der fünf Aktionen;
     reaktion leer oder adaptiv/informieren/abwarten/maladaptiv, ab der ersten Warnung konstant
  5. code.csv vorhanden, gleiche Spiel-ID, Teilnahmecode mit gültiger Prüfziffer
  6. setup.csv vorhanden, gleiche Spiel-ID, 0/1-Angaben, Vorrat und Wasser 0–21 Tage,
     Bargeld-Klasse 1–4 (wie VO02 im Survey)
  7. (wenn ein Survey-Export da ist) Code kommt dort genau einmal vor; Abgleich der
     Spielangaben mit den Survey-Antworten (Abweichungen nur als Hinweis, kein Fehler)
Gibt am Ende die Zahl gültiger Sitzungen aus; Exit-Code 1, wenn eine ungültig ist.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import teilnahmecode as tc  # noqa: E402
from logbuch import SPALTEN_CODE, SPALTEN_SETUP  # noqa: E402

PROJEKT = Path(__file__).parent.parent
AKTIONEN = {"einkaufen", "tanken", "apotheke_arzt", "anlaufstelle", "gebiet_verlassen"}
EXPORT_STANDARD = PROJEKT / "survey" / "export" / "personen_echt.csv"


def pruefe_sitzung(game_datei, export=None):
    """Gibt (fehler, hinweise) zurück."""
    fehler, hinweise = [], []
    ref_g = pd.read_csv(PROJEKT / "daten" / "game_long.csv", nrows=1)
    g = pd.read_csv(game_datei, keep_default_na=False)
    code_datei = Path(str(game_datei).replace("_game_long.csv", "_code.csv"))
    setup_datei = Path(str(game_datei).replace("_game_long.csv", "_setup.csv"))

    # --- Teilnahmecode ------------------------------------------------------
    code = None
    if not code_datei.exists():
        fehler.append("code.csv fehlt (Demo-Sitzung?)")
    else:
        c = pd.read_csv(code_datei, dtype={"teilnahmecode": str})
        if list(c.columns) != SPALTEN_CODE or len(c) != 1:
            fehler.append("code.csv: falsche Spalten oder nicht genau eine Zeile")
        else:
            code = c.teilnahmecode.iloc[0]
            if not tc.ist_gueltig(code):
                fehler.append(f"Teilnahmecode {code} ungültig")
            if len(g) and set(g.person) != set(c.person):
                fehler.append("Spiel-ID in code.csv passt nicht")
    # --- Spielangaben -------------------------------------------------------
    setup = None
    if not setup_datei.exists():
        fehler.append("setup.csv fehlt")
    else:
        setup = pd.read_csv(setup_datei)
        if list(setup.columns) != SPALTEN_SETUP or len(setup) != 1:
            fehler.append("setup.csv: falsche Spalten oder nicht genau eine Zeile")
        else:
            for sp in ["kinder", "auto", "medikamente", "heizung_ohne_strom", "kanal_batterieradio",
                       "vorsorge_hausapotheke", "vorsorge_powerbank"]:
                if not setup[sp].isin([0, 1]).all():
                    fehler.append(f"{sp} nicht 0/1")
            if not setup.vorrat_tage.between(0, 21).all():
                fehler.append("vorrat_tage außerhalb 0–21")
            if not setup.wasser_tage.between(0, 21).all():
                fehler.append("wasser_tage außerhalb 0–21")
            if not setup.bargeld.isin([1, 2, 3, 4]).all():
                fehler.append("bargeld nicht 1–4")
    # --- Abgleich mit dem Survey-Export -----------------------------------------
    if export is not None and code is not None:
        treffer = export[export.teilnahmecode == code]
        if len(treffer) == 0:
            fehler.append(f"Code {code} nicht im Survey-Export")
        elif len(treffer) > 1:
            fehler.append(f"Code {code} mehrfach im Survey-Export")
        elif setup is not None:
            for sp in ["kinder", "auto", "medikamente", "heizung_ohne_strom", "kanal_batterieradio",
                       "bargeld", "vorsorge_hausapotheke", "vorsorge_powerbank"]:
                if sp in treffer and pd.notna(treffer[sp].iloc[0]) and int(treffer[sp].iloc[0]) != int(setup[sp].iloc[0]):
                    hinweise.append(f"{sp}: Survey {int(treffer[sp].iloc[0])}, Spiel {int(setup[sp].iloc[0])}")
    if list(g.columns) != list(ref_g.columns):
        fehler.append(f"Spalten game_long: {list(g.columns)}")
        return fehler, hinweise
    if len(g) == 0:
        return fehler + ["game_long ist leer (Abbruch vor der ersten Entscheidung)"], hinweise
    if list(g.stunde) != list(range(1, len(g) + 1)) or len(g) > 72:
        fehler.append("Stunden nicht lückenlos 1, 2, 3, …")
    if not (g.warnung.isin([0, 1]).all() and g.handeln.isin([0, 1]).all()):
        fehler.append("warnung/handeln nicht 0/1")
    if not g.nachbarn.between(0, 1).all():
        fehler.append("nachbarn außerhalb 0–1")
    if not (g.reaktionszeit_s > 0).all():
        fehler.append("Reaktionszeit <= 0")
    if g.handeln.sum() > 1 or (g.handeln.sum() == 1 and g.handeln.iloc[-1] != 1):
        fehler.append("handeln = 1 darf nur in der letzten Zeile stehen")
    # Gesamtreaktion: leer (noch nicht gefragt) oder eine der vier Reaktionen; Detail nur
    # bei maladaptiv (horten/verdraengen). Einmal gesetzt, bleibt sie bis zum Ende gleich.
    if not g.reaktion.isin(["", "adaptiv", "informieren", "abwarten", "maladaptiv"]).all():
        fehler.append("reaktion: unbekannter Wert")
    mal = g.reaktion == "maladaptiv"
    if not (g.reaktion_detail[mal].isin(["horten", "verdraengen"]).all() and (g.reaktion_detail[~mal] == "").all()):
        fehler.append("reaktion_detail passt nicht zu reaktion")
    gesetzt = g[g.reaktion != ""]
    if len(gesetzt) and ((gesetzt.reaktion.nunique() > 1) or (g.reaktion.iloc[gesetzt.index[0]:] == "").any()):
        fehler.append("reaktion wechselt oder wird wieder leer")
    if len(gesetzt) and not (g.warnung[gesetzt.index] == 1).all():
        fehler.append("reaktion vor der Warnung gesetzt")
    leer = g.aktion == ""
    if not ((leer == (g.handeln == 0)).all() and set(g.aktion[~leer]) <= AKTIONEN):
        fehler.append("aktion passt nicht zu handeln")
    return fehler, hinweise


def main():
    ordner = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJEKT / "game" / "logs"
    export_pfad = Path(sys.argv[2]) if len(sys.argv) > 2 else EXPORT_STANDARD
    export = None
    if export_pfad.exists():
        export = pd.read_csv(export_pfad, dtype={"teilnahmecode": str})
        print(f"Abgleich mit Survey-Export: {export_pfad} ({len(export)} Personen)\n")
    dateien = sorted(ordner.glob("sitzung_*_game_long.csv"))
    if not dateien:
        print(f"Keine Sitzungen in {ordner}")
        return 0
    schlecht = 0
    for d in dateien:
        f, h = pruefe_sitzung(d, export)
        status = "ok" if not f else "FEHLER: " + "; ".join(f)
        if h:
            status += "  (Hinweis: " + "; ".join(h) + ")"
        schlecht += bool(f)
        print(f"{d.name:45s} {status}")
    print(f"\n{len(dateien) - schlecht} von {len(dateien)} Sitzungen gültig.")
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(main())
