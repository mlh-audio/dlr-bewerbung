"""Hauptlauf Modul B (Herdenschutz durch Vorsorge), Präregistrierung V2 Teil 1 7.4 und Nachtrag 2b.
Nur RECHNEN und VERSIEGELN, keine Auswertung. ALLE DATEN SIMULIERT.

Zellen (alle mit S = an, Seeds 8000–8029 in allen Zellen gleich, gepaart):
  A  α (0, 5, …, 100 %) × Last L (R0, alle an) × Verteilung V (gleich, geklumpt), Arm 1      84 Zellen
  B  α × „rand“, nur R0, Arm 1                                                               21 Zellen
  C  α × L, geklumpt, Arm 2 (G1–G4 fest)                                                      42 Zellen
  D  Wege-Knockouts 2³ (ohne „keiner aus“) bei α = 10, 50, 80, 90 %, R0, geklumpt, Arm 1        28 Zellen
  E  Bündel nur_vorraete / nur_information bei α = 10, 50, 80, 90 %, R0, geklumpt, Arm 1        8 Zellen
„alle an“ = Design A nach der Vorprüfung: K = 1, W, H, N, M, A (F gestrichen).
Aufruf: .venv/bin/python validierung/09_modulb_hauptlauf_v2.py [--schnell]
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

ALPHAS = [round(0.05 * i, 2) for i in range(21)]
LASTEN = {"R0": {"S": 1}, "alle_an": {"K": 1, "W": 1, "H": 1, "N": 1, "M": 1, "A": 1, "S": 1}}
WEGE = ["kapazitaet", "hilfe", "information"]


def zellen():
    z = []
    for a, l, v in itertools.product(ALPHAS, LASTEN, ("gleich", "geklumpt")):
        z.append(dict(block="A", alpha=a, last=l, verteilung=v, arm=1, wege_aus="", buendel="alles"))
    for a in ALPHAS:
        z.append(dict(block="B", alpha=a, last="R0", verteilung="rand", arm=1, wege_aus="", buendel="alles"))
    for a, l in itertools.product(ALPHAS, LASTEN):
        z.append(dict(block="C", alpha=a, last=l, verteilung="geklumpt", arm=2, wege_aus="", buendel="alles"))
    for a in (0.10, 0.50, 0.80, 0.90):
        for k in range(1, 4):
            for aus in itertools.combinations(WEGE, k):
                z.append(dict(block="D", alpha=a, last="R0", verteilung="geklumpt", arm=1,
                              wege_aus="+".join(aus), buendel="alles"))
        for b in ("nur_vorraete", "nur_information"):
            z.append(dict(block="E", alpha=a, last="R0", verteilung="geklumpt", arm=1, wege_aus="", buendel=b))
    return z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--schnell", action="store_true", help="Rauchtest: 4 Zellen × 2 Seeds")
    args = ap.parse_args()
    endung = "_rauchtest" if args.schnell else ""
    seeds = list(range(8000, 8002 if args.schnell else 8030))
    t0 = time.time()
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(**basis["bevoelkerung"])
    param, personen = abm.lade()
    zl = zellen()
    if args.schnell:
        zl = [zl[0], zl[85], zl[-1], zl[-10]]
    aufgaben = []
    for z in zl:
        sz = {**abm.zelle_szenario(LASTEN[z["last"]], faktoren, basis), "modul_b_alpha": z["alpha"],
              "modul_b_arm": z["arm"], "modul_b_verteilung": z["verteilung"],
              "modul_b_wege_aus": z["wege_aus"].split("+") if z["wege_aus"] else [],
              "modul_b_buendel": z["buendel"]}
        for s in seeds:
            aufgaben.append({"seed": s, "szenario": sz, **z})
    print(f"Modul B: {len(zl)} Zellen × {len(seeds)} Seeds = {len(aufgaben)} Läufe", flush=True)
    kz, gr, _ = abm.plan_rechnen(param, personen, aufgaben)
    pfade = {"laeufe": VAL / f"modulb_hauptlauf_laeufe{endung}.csv.gz",
             "kennzahlen": VAL / f"modulb_hauptlauf_kennzahlen{endung}.csv.gz"}
    gr.to_csv(pfade["laeufe"], index=False, compression={"method": "gzip", "mtime": 0})
    kz.to_csv(pfade["kennzahlen"], index=False, compression={"method": "gzip", "mtime": 0})
    zeilen = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  validierung/{p.name}" for p in pfade.values()]
    zeilen.append("# Rohläufe Modul B; erst öffnen, wenn Nachtrag 2b auf OSF registriert ist.")
    (VAL / f"modulb_hauptlauf_versiegelt{endung}.sha256").write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    prot = {"hinweis": "SIMULIERT. Nur Umfang und Laufzeit.", "zellen": len(zl), "seeds": [seeds[0], seeds[-1]],
            "laeufe": len(aufgaben), "abm_sha256": hashlib.sha256((ORDNER / "abm.py").read_bytes()).hexdigest(),
            "laufzeit_s": round(time.time() - t0, 1), "ende": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    (VAL / f"modulb_hauptlauf_protokoll{endung}.json").write_text(json.dumps(prot, indent=2, ensure_ascii=False),
                                                                encoding="utf-8")
    print(json.dumps(prot, ensure_ascii=False, indent=1))
    print("\n".join(zeilen))


if __name__ == "__main__":
    main()
