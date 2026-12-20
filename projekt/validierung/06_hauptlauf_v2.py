"""Hauptlauf Design A (Präregistrierung V2, OSF https://osf.io/kb58w/) – nur RECHNEN und VERSIEGELN.

ALLE DATEN SIND SIMULIERT (synthetische Bevölkerung, Modell Version 2).

Plan nach der Vorprüfung (validierung/vorpruefung_v2_kennwerte.json):
  * Faktor F gestrichen → 3 × 2^6 = 192 Zellen: K ∈ {0,1,2}, W, H, N, M, A, S ∈ {0,1}.
  * n = 30 Läufe je Zelle (n_H = 30 aus der verblindeten Laufzahlregel), Seeds 0–29 in ALLEN Zellen
    (gemeinsame Zufallszahlen, gepaart).
  * Platzhalter-Test (7.5): platzhalter_gruppen = 20 in jedem Lauf.

Dieses Skript wertet NICHTS aus. Es schreibt die Rohläufe gzip-komprimiert und ihren SHA-256.
Die Rohläufe werden erst geöffnet, wenn Teil 2 der Präregistrierung (mit dem Hash des
Auswertungsskripts) auf OSF registriert ist.

Aufruf:  .venv/bin/python validierung/06_hauptlauf_v2.py [--schnell]
Ausgaben (validierung/): hauptlauf_v2_laeufe.csv.gz (VERSIEGELT), hauptlauf_v2_kennzahlen.csv.gz
(VERSIEGELT), hauptlauf_v2_versiegelt.sha256, hauptlauf_v2_protokoll.json (nur Umfang, Laufzeit)
"""
import argparse
import hashlib
import itertools
import json
import sys
import time
from pathlib import Path

ORDNER = Path(__file__).resolve().parent.parent
VAL = ORDNER / "validierung"
sys.path.insert(0, str(ORDNER))
import abm  # noqa: E402

FAKTOREN = {"K": [0, 1, 2], "W": [0, 1], "H": [0, 1], "N": [0, 1], "M": [0, 1], "A": [0, 1], "S": [0, 1]}
PLATZHALTER = 20


def main():
    ap = argparse.ArgumentParser(description="Hauptlauf Design A (nur rechnen und versiegeln)")
    ap.add_argument("--schnell", action="store_true", help="Rauchtest: 4 Zellen × 2 Seeds")
    args = ap.parse_args()
    endung = "_rauchtest" if args.schnell else ""
    seeds = list(range(2 if args.schnell else 30))

    t0 = time.time()
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(**basis["bevoelkerung"])
    param, personen = abm.lade()
    if abm.bevoelkerung_laden(1) is None:
        sys.exit("Keine synthetische Bevölkerung – der Hauptlauf braucht sie.")

    namen = list(FAKTOREN)
    zellen = [dict(zip(namen, st)) for st in itertools.product(*FAKTOREN.values())]
    if args.schnell:
        zellen = zellen[:2] + zellen[-2:]
    aufgaben = []
    for st in zellen:
        sz = {**abm.zelle_szenario(st, faktoren, basis), "platzhalter_gruppen": PLATZHALTER}
        name = "".join(f"{k}{v}" for k, v in st.items())
        for s in seeds:
            aufgaben.append({"seed": s, "szenario": sz, "zelle": name, **st})
    print(f"Hauptlauf: {len(zellen)} Zellen × {len(seeds)} Seeds = {len(aufgaben)} Läufe", flush=True)
    kz, gr, _ = abm.plan_rechnen(param, personen, aufgaben)

    pfade = {"laeufe": VAL / f"hauptlauf_v2_laeufe{endung}.csv.gz",
             "kennzahlen": VAL / f"hauptlauf_v2_kennzahlen{endung}.csv.gz"}
    gr.to_csv(pfade["laeufe"], index=False, compression={"method": "gzip", "mtime": 0})
    kz.to_csv(pfade["kennzahlen"], index=False, compression={"method": "gzip", "mtime": 0})
    zeilen = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  validierung/{p.name}" for p in pfade.values()]
    zeilen.append("# Rohläufe des Hauptlaufs Design A; erst öffnen, wenn Teil 2 auf OSF registriert ist.")
    (VAL / f"hauptlauf_v2_versiegelt{endung}.sha256").write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    abm_sha = hashlib.sha256((ORDNER / "abm.py").read_bytes()).hexdigest()
    prot = {"hinweis": "SIMULIERT. Nur Umfang und Laufzeit, keine Ergebnisse.", "zellen": len(zellen),
            "seeds": [seeds[0], seeds[-1]], "laeufe": len(aufgaben), "platzhalter_gruppen": PLATZHALTER,
            "abm_sha256": abm_sha, "laufzeit_s": round(time.time() - t0, 1),
            "ende": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    (VAL / f"hauptlauf_v2_protokoll{endung}.json").write_text(json.dumps(prot, indent=2, ensure_ascii=False),
                                                             encoding="utf-8")
    print(json.dumps(prot, ensure_ascii=False, indent=1))
    print("\n".join(zeilen))


if __name__ == "__main__":
    main()
