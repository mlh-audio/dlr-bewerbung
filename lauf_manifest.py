"""Lauf-Manifest: hält fest, womit ein Gesamtlauf gerechnet wurde.

Schreibt `ergebnisse/lauf_manifest.json`. Aufgerufen am Ende von `alles_ausfuehren.sh`:

    .venv/bin/python lauf_manifest.py --start <Unix-Zeit des Starts> [--schnell]

Warum? Ergebnisse sind nur nachvollziehbar, wenn man weiß, mit welchem Code-Stand (Git-Commit),
welchen Paketversionen, welcher Bevölkerung und welchen Masten sie entstanden sind. Das Manifest
ist die „Packungsbeilage“ eines Laufs (Plan V2, Punkt V-3).

Es enthält nur Metadaten, keine Daten über Personen: Bevölkerungsquelle heißt nur „Campus-File“,
„Ersatz“ oder „Gitter“, Masten nur die Quelle und die Anzahl.
"""

import argparse
import datetime as dt
import json
import platform
import subprocess
import sys
from importlib import metadata
from pathlib import Path

HIER = Path(__file__).resolve().parent
ZIEL = HIER / "ergebnisse" / "lauf_manifest.json"

# Pakete, deren Version die Ergebnisse beeinflussen kann (die volle Liste steht in requirements-lock.txt)
PAKETE = ["numpy", "pandas", "scipy", "statsmodels", "semopy", "pgmpy", "matplotlib",
          "pyproj", "shapely", "pygame", "pymc", "arviz"]


def git(*argumente):
    """Git-Befehl im Projektordner; gibt None zurück, wenn es (noch) kein Repository gibt."""
    try:
        r = subprocess.run(["git", *argumente], cwd=HIER, capture_output=True, text=True, timeout=20)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def paketversionen():
    """Installierte Versionen der wichtigen Pakete; fehlende Pakete als None."""
    v = {}
    for p in PAKETE:
        try:
            v[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            v[p] = None
    return v


def bevoelkerung_und_masten():
    """Fragt abm.py, welche Bevölkerung es lädt (dieselbe Logik wie im Lauf).

    Masten: V1 kennt nur die schematischen Blöcke (mast = 1-km-Zelle bzw. 10 × 10 Gitterzellen).
    Sobald `bevoelkerung.lade_fuer_abm(mast_quelle=...)` existiert (Paket 2a), steht hier die
    gewählte Quelle; bis dahin „schematisch“."""
    sys.path.insert(0, str(HIER))
    info = {"bevoelkerung_quelle": None, "bevoelkerung_text": None, "replikate": None,
            "agenten": None, "mast_quelle": "schematisch", "masten_anzahl": None}
    try:
        import abm
        abm.bevoelkerung_aktivieren()
        pop = abm.bevoelkerung_laden(1)
        if pop is None:
            info["bevoelkerung_quelle"] = "gitter"
        else:
            q = abm.BEVOELKERUNG.get("quelle")
            info["bevoelkerung_quelle"] = {"standard": "campus-file", "ersatz": "ersatz"}.get(q, q)
            info["replikate"] = abm.BEVOELKERUNG.get("replikate")
            personen = pop[0] if isinstance(pop, tuple) else pop
            info["agenten"] = int(len(personen))
            raum = pop[1] if isinstance(pop, tuple) and len(pop) > 1 else None
            if isinstance(raum, dict) and "mast" in raum:
                import numpy as np
                info["masten_anzahl"] = int(len(np.unique(raum["mast"])))
            if isinstance(raum, dict) and raum.get("mast_quelle"):
                info["mast_quelle"] = raum["mast_quelle"]
        info["bevoelkerung_text"] = abm.bevoelkerung_beschreibung()
    except Exception as fehler:          # das Manifest soll den Lauf nie abbrechen lassen
        info["fehler"] = f"{type(fehler).__name__}: {fehler}"
    return info


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", type=float, help="Unix-Zeit des Laufstarts (date +%%s)")
    ap.add_argument("--schnell", action="store_true", help="Lauf war mit --schnell")
    a = ap.parse_args()

    jetzt = dt.datetime.now().astimezone()
    dauer = None if a.start is None else round((jetzt.timestamp() - a.start) / 60, 1)
    status = git("status", "--porcelain")
    manifest = {
        "erstellt": jetzt.isoformat(timespec="seconds"),
        "modus": "schnell" if a.schnell else "voll",
        "laufzeit_min": dauer,
        "git": {
            "commit": git("rev-parse", "HEAD"),
            "zweig": git("rev-parse", "--abbrev-ref", "HEAD"),
            "tag": git("describe", "--tags", "--exact-match"),
            # True heißt: es gab nicht eingecheckte Änderungen; der Commit allein reicht dann nicht
            "geaendert": None if status is None else bool(status),
        },
        "python": platform.python_version(),
        "pakete": paketversionen(),
        "rechner": {"system": platform.system(), "version": platform.release(),
                    "prozessor": platform.machine(), "kerne": __import__("os").cpu_count()},
        # Seeds: jedes Skript rechnet Lauf i mit seed_basis + i (common random numbers);
        # die Bevölkerung nutzt den festen Basis-Seed aus bevoelkerung/02_seed_campusfile.py.
        "seeds": {"regel": "Lauf i: seed_basis + i; Replikat = seed mod 20 + 1",
                  "bevoelkerung_basis_seed": 20261217},
        **bevoelkerung_und_masten(),
        "hinweis": "Alle Verhaltensdaten sind simuliert.",
    }
    ZIEL.parent.mkdir(exist_ok=True)
    ZIEL.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Lauf-Manifest geschrieben: {ZIEL.relative_to(HIER)} "
          f"(Bevölkerung: {manifest['bevoelkerung_quelle']}, Masten: {manifest['mast_quelle']}, "
          f"Commit: {(manifest['git']['commit'] or 'kein Git')[:10]})")


if __name__ == "__main__":
    main()
