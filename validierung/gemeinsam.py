"""Gemeinsame Hilfen für die Validierungsskripte (validierung/).

ALLE Modellwerte sind SIMULIERT (simulierte Befragte, synthetische Bevölkerung).

Was hier passiert:
  * Pfade setzen und abm.py importieren (abm.py selbst wird NICHT verändert).
  * Rechenmodus wählen:
      - Standard: synthetische Bevölkerung Sankt Augustin (56.060 Agenten, abm.bevoelkerung_aktivieren()).
      - --gitter: 50×50-Gitter (2.500 Agenten), nur für schnelle Tests.
  * lauf(): EIN Simulationslauf mit Szenario-Overrides und optionalen Änderungen an der
    Bevölkerung (z. B. "Anteil, der die Leuchttürme kennt"). Diese beiden Größen sind
    Merkmale der Agenten, keine Szenario-Schlüssel; darum werden sie hier in einer KOPIE der
    Agententabelle neu ausgelost. abm.py bleibt unverändert.
  * viele_laeufe(): mehrere Läufe parallel über abm.parallel (fork, Replikate geteilt).
"""
import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent.parent        # Projektordner
VAL = ORDNER / "validierung"
sys.path.insert(0, str(ORDNER))
import abm  # noqa: E402

EINWOHNER_STADT = 56060      # Sankt Augustin (Zensus 2022), für Umrechnungen je Leuchtturm
LEUCHTTUERME_STADT = 6       # KAT-Leuchttürme in Sankt Augustin (Stadt Sankt Augustin)

# Agenten-Merkmale, die wir als Anteil verändern dürfen (Spalte in personen_skalen.csv)
MERKMALE = {"anteil_kennt_anlaufstelle": "kennt_anlaufstelle",
            "anteil_batterieradio": "kanal_batterieradio"}

PARAM, PERSONEN = abm.lade()


def argumente(beschreibung):
    """Gemeinsame Kommandozeile: --gitter (Testmodus), --schnell (weniger Läufe), --prozesse."""
    ap = argparse.ArgumentParser(description=beschreibung)
    ap.add_argument("--gitter", action="store_true",
                    help="50×50-Gitter statt synthetischer Bevölkerung (nur zum Testen)")
    ap.add_argument("--schnell", action="store_true", help="wenige Läufe (Rauchtest)")
    ap.add_argument("--prozesse", type=int, default=None, help="Anzahl paralleler Prozesse")
    return ap


def modus_setzen(args):
    """Bevölkerungsmodus an (Standard) oder Gitter (Test). Gibt einen Kurztext für Fußnoten zurück."""
    if args.prozesse:
        abm.BEVOELKERUNG["prozesse"] = args.prozesse
    if args.gitter:
        abm.bevoelkerung_aktivieren(False)
    else:
        abm.bevoelkerung_aktivieren(True)
    return abm.bevoelkerung_beschreibung()


def _agenten_aendern(agenten, aenderungen, rng):
    """Kopie der Agententabelle, in der die gewünschten Merkmale mit dem Ziel-Anteil
    neu gezogen werden. Damit die Änderung 'sparsam' ist, werden nur so viele Agenten
    umgeschaltet, wie für den neuen Anteil nötig sind (die übrigen bleiben, wie sie waren)."""
    ag = agenten.copy()
    for name, ziel in aenderungen.items():
        spalte = MERKMALE[name]
        x = ag[spalte].to_numpy().astype(int).copy()
        n = len(x)
        soll = int(round(ziel * n))
        ist = int(x.sum())
        if soll > ist:       # zusätzliche Agenten einschalten
            kandidaten = np.flatnonzero(x == 0)
            x[rng.choice(kandidaten, soll - ist, replace=False)] = 1
        elif soll < ist:     # Agenten ausschalten
            kandidaten = np.flatnonzero(x == 1)
            x[rng.choice(kandidaten, ist - soll, replace=False)] = 0
        ag[spalte] = x
    return ag


def lauf(aufgabe):
    """Ein Lauf. aufgabe = (szenario_dict, merkmal_aenderungen_dict, seed, kennung).
    Gibt (kennung, DataFrame, Agentenzahl) zurück."""
    szenario, aenderungen, seed, kennung = aufgabe
    szenario = dict(szenario or {})
    if aenderungen:
        rng = np.random.default_rng(10_000 + int(seed))
        if abm.BEVOELKERUNG["aktiv"]:
            geladen = abm.bevoelkerung_laden(int(seed) % abm.BEVOELKERUNG["replikate"] + 1)
        else:
            geladen = None
        if geladen is not None:
            agenten, raum = geladen
            szenario.setdefault("einwohner_faktor", len(agenten) / 2500)
        else:
            # Gitter: die Befragten werden wie in abm.simuliere gezogen, dann geändert
            n = abm.STANDARD_SZENARIO["n_seite"] ** 2
            idx = np.random.default_rng(seed).integers(0, len(PERSONEN), n)
            agenten, raum = PERSONEN.iloc[idx].reset_index(drop=True), None
        agenten = _agenten_aendern(agenten, aenderungen, rng)
        df = abm.simuliere(PARAM, PERSONEN, szenario, seed=seed, raum=raum, agenten=agenten)
        return kennung, df, len(agenten)
    df = abm.simuliere(PARAM, PERSONEN, szenario, seed=seed)
    n = EINWOHNER_STADT if abm.BEVOELKERUNG["aktiv"] else abm.STANDARD_SZENARIO["n_seite"] ** 2
    return kennung, df, n


def viele_laeufe(aufgaben):
    """Alle Aufgaben rechnen (parallel im Bevölkerungsmodus, über abm.parallel)."""
    return abm.parallel(lauf, aufgaben, [a[2] for a in aufgaben])


def fussnote(text):
    return ("SIMULIERTE Daten (simulierte Befragte, " + text + "). "
            "Keine Messung realer Personen.")
