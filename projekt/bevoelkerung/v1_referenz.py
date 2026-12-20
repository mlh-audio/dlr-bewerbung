"""
V1-Gleichheitstest für die Bevölkerungs-Schnittstelle (Paket 2a)
================================================================

Regel aus dem Grundblock V2: „Alles Neue hinter einem Schalter mit V1-Standard.“
Für die Bevölkerung heißt das: lade_fuer_abm() mit den Standard-Einstellungen
(merkmale="v1", mast_quelle="schematisch", seed="standard") muss Byte für Byte
dieselben Agenten und denselben Raum liefern wie der Stand v1.0 (Commit baae9dd).

Wie wird „gleich“ geprüft?
--------------------------
Ein Fingerabdruck (SHA-256) über
  * die Agententabelle: Spaltennamen, Datentypen und pandas.util.hash_pandas_object
    (ein Hash je Zeile über alle Werte, inkl. Index), und
  * jedes Array in raum (Datentyp, Form und die rohen Bytes).
Ändert sich auch nur ein Wert, eine Spaltenreihenfolge oder ein Datentyp, ändert sich der Hash.

Der Referenz-Hash wurde EINMAL vor allen V2-Änderungen gerechnet (18.12.2026), als der Code in
bevoelkerung/ nachweislich gleich v1.0 war (`git diff v1.0 -- bevoelkerung/` leer) und die
Agentendateien die von v1.0 waren. Dazu werden die SHA-256 der Agentendateien selbst
gespeichert: Sie liegen nicht in git (Mikrodaten-Kopien, .gitignore), darum sichert dieser Hash,
dass sie unverändert bleiben.

Aufruf:
    .venv/bin/python bevoelkerung/v1_referenz.py --schreiben   # nur einmal (schon geschehen)
    .venv/bin/python bevoelkerung/v1_referenz.py               # prüfen
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
sys.path.insert(0, str(ORDNER.parent))
REFERENZ = ORDNER / "daten" / "v1_referenz_hash.json"

# Welche Replikate werden festgehalten?  r01 und r02 (Standard-Seed) und r01 des Ersatz-Seeds
# reichen, um Code-Änderungen zu erkennen; die Datei-Hashes decken alle 40 Dateien ab.
FAELLE = [(1, "standard"), (2, "standard"), (1, "ersatz")]


# Schlüssel von raum, die es in V1 gab.  Neue Schlüssel (mast_anzahl, mast_xy, mast_gewicht,
# mast_quelle) liest abm.py im V1-Pfad nicht; sie gehen darum nicht in den Fingerabdruck ein.
V1_RAUM = ("mast", "nachbarn")


def fingerabdruck(agenten, raum):
    """SHA-256 über Agententabelle und die V1-Raum-Arrays (siehe Modulkopf)."""
    h = hashlib.sha256()
    h.update(json.dumps(list(map(str, agenten.columns))).encode())
    h.update(json.dumps([str(t) for t in agenten.dtypes]).encode())
    h.update(pd.util.hash_pandas_object(agenten, index=True).to_numpy().tobytes())
    for schluessel in V1_RAUM:
        wert = np.ascontiguousarray(raum[schluessel])
        h.update(schluessel.encode())
        h.update(str(wert.dtype).encode())
        h.update(str(wert.shape).encode())
        h.update(wert.tobytes())
    return h.hexdigest()


def datei_hash(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def aktuelle_werte():
    from bevoelkerung import lade_fuer_abm          # bevoelkerung/bevoelkerung.py (Skriptordner)
    werte = {}
    for rep, seed in FAELLE:
        a, r = lade_fuer_abm(rep, seed=seed)            # nur Standard-Schalter!
        werte[f"{seed}_r{rep:02d}"] = fingerabdruck(a, r)
    return werte


def agentendateien():
    """Hashes der V1-Agentendateien (nur die Ebene agenten/, nicht agenten/v2/)."""
    return {p.name: datei_hash(p) for p in sorted((ORDNER / "agenten").glob("*.csv.gz"))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--schreiben", action="store_true", help="Referenz neu schreiben (nur auf v1.0-Stand!)")
    a = ap.parse_args()
    if a.schreiben:
        if REFERENZ.exists():
            sys.exit(f"{REFERENZ} gibt es schon – die Referenz wird nicht überschrieben.")
        ref = {"stand": "v1.0 (Commit baae9dd), gerechnet 18.12.2026 vor den V2-Änderungen",
               "fingerabdruck_lade_fuer_abm": aktuelle_werte(),
               "agentendateien_sha256": agentendateien()}
        REFERENZ.write_text(json.dumps(ref, indent=2, ensure_ascii=False) + "\n")
        print(f"Referenz geschrieben: {REFERENZ}")
        return
    ref = json.loads(REFERENZ.read_text())
    ok = True
    for k, v in aktuelle_werte().items():
        gleich = v == ref["fingerabdruck_lade_fuer_abm"][k]
        ok &= gleich
        print(f"  lade_fuer_abm {k}: {'gleich v1.0' if gleich else 'ABWEICHUNG'}")
    akt = agentendateien()
    for k, v in ref["agentendateien_sha256"].items():
        if akt.get(k) != v:
            ok = False
            print(f"  Agentendatei {k}: ABWEICHUNG")
    print("V1-Gleichheit:", "bestanden" if ok else "NICHT bestanden")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
