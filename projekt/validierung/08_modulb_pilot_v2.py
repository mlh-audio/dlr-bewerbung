"""Pilot Modul B (Herdenschutz durch Vorsorge), Präregistrierung V2 Teil 1, 7.4.

ALLE DATEN SIND SIMULIERT.

Präregistriert:
  * δ_B = max(2 h; 10 % von Y2_G1 bei α = 10 %), Grundniveau aus dem Pilot (NUR α = 10 %, kein Kontrast).
    Y2_G1 = Mangel-Personenstunden der NICHT vorsorgenden Mitglieder von G1 (Teil „ohne_bbk“).
  * Laufzahl: 30 je Zelle; liegt die halbe Breite des 97,5-%-KI (verblindet, nur SD von IE) über δ_B/2,
    gilt die Regel aus 7.2 entsprechend (kleinstes Vielfaches von 10 bis 200).
  * IE_G1(80 %) = Y2_G1(80 %) − Y2_G1(10 %), Hauptfall: R0, sozial geklumpt, Arm 1.
VERBLINDUNG: Von IE wird NUR die Standardabweichung ausgegeben. Rohläufe versiegelt (SHA-256).
Seeds 9100–9129 (Pilotbereich, nicht im Hauptlauf).

Aufruf: .venv/bin/python validierung/08_modulb_pilot_v2.py [--schnell]
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ORDNER = Path(__file__).resolve().parent.parent
VAL = ORDNER / "validierung"
sys.path.insert(0, str(ORDNER))
import abm  # noqa: E402

Z975 = 2.241403   # zweiseitig 97,5 %


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--schnell", action="store_true")
    args = ap.parse_args()
    endung = "_rauchtest" if args.schnell else ""
    seeds = list(range(9100, 9103 if args.schnell else 9130))
    t0 = time.time()
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(**basis["bevoelkerung"])
    param, personen = abm.lade()
    grund = abm.zelle_szenario({"S": 1}, faktoren, basis)
    aufgaben = []
    for alpha in (0.10, 0.80):
        sz = {**grund, "modul_b_alpha": alpha, "modul_b_arm": 1, "modul_b_verteilung": "geklumpt"}
        for s in seeds:
            aufgaben.append({"seed": s, "szenario": sz, "alpha": alpha})
    _, gr, _ = abm.plan_rechnen(param, personen, aufgaben)
    roh = VAL / f"modulb_pilot_laeufe{endung}.csv.gz"
    gr.to_csv(roh, index=False, compression={"method": "gzip", "mtime": 0})
    sha = hashlib.sha256(roh.read_bytes()).hexdigest()
    g1 = gr[(gr.gruppe == "G1") & (gr.teil == "ohne_bbk")].pivot_table(index="seed", columns="alpha", values="Y2")
    niveau = float(g1[0.10].mean())
    delta_b = max(2.0, 0.1 * niveau)
    ie = (g1[0.80] - g1[0.10]).values
    sd = float(np.std(ie, ddof=1))
    del ie
    n = next((k for k in range(30, 201, 10) if Z975 * sd / np.sqrt(k) <= delta_b / 2), None)
    kenn = {"hinweis": "SIMULIERT. Pilot Modul B; IE nur als SD (verblindet).", "seeds": [seeds[0], seeds[-1]],
            "laeufe": len(aufgaben), "Y2_G1_ohne_bbk_alpha10": niveau, "delta_B": delta_b,
            "sd_IE80_verblindet": sd, "n_B": n if n else 200, "reicht_200": n is not None,
            "abm_sha256": hashlib.sha256((ORDNER / "abm.py").read_bytes()).hexdigest(),
            "rohlaeufe_sha256": sha, "laufzeit_s": round(time.time() - t0, 1)}
    (VAL / f"modulb_pilot_kennwerte{endung}.json").write_text(json.dumps(kenn, indent=2, ensure_ascii=False),
                                                            encoding="utf-8")
    print(json.dumps(kenn, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
