"""Auswertung des Hauptlaufs Design A (Präregistrierung V2: Teil 1 https://osf.io/kb58w/, Teil 2 siehe --teil2).

ALLE DATEN SIND SIMULIERT (synthetische Bevölkerung, Modell Version 2).

Dieses Skript öffnet die versiegelten Rohläufe erst, wenn
  (1) der Link der registrierten Teil-2-Registrierung übergeben wird (--teil2 https://osf.io/…) und
  (2) der SHA-256 der Rohläufe mit validierung/hauptlauf_v2_versiegelt.sha256 übereinstimmt.

Präregistrierte Auswertung (Teil 1, Abschnitte 6 und 7; Teil 2):
  * Faktoren nach der Vorprüfung: K (0/1/2), W, H, N, M, A, S; F gestrichen.
  * Gesamt-Compound je Gruppe g und Maß Y (Kältestufe 1, S = an), je Seed gepaart:
      IC_g = [Y_g(alle an) − Y_g(R0)] − Σ_f [Y_g(nur f) − Y_g(R0)],  f ∈ {K=1, W, H, N, M, A}
    Δ = IC_G1 − IC_Mitte.
  * H-A1 (Y1, δ = 2 pp) und H-A2 (Y2, δ = 4,61 h): 98,75-%-Intervall (α = 0,0125).
  * Entscheidung über das Intervall gegen δ: bestätigt / widerlegt / umgekehrt /
    nachweisbar unter Mindestrelevanz / unklar.
  * Intervalle: Perzentil-Bootstrap über Seeds (10.000), Kontrolle Normal-Intervall aus MCSE;
    weichen beide um > 10 % der Breite ab, das breitere.
  * S-A1 (Gatekeeping je Maß, Holm über 6 in Intervallen): Δ_g für G2, G3, G4 × Y1, Y2.
  * S-A2 (Holm über 2): K(1) × A für G1 gegen Mitte auf Y1 und Y2.
  * Beschreibend: Y1_ohne_info und g1_inkl_gu als Sensitivität (falls in den Rohläufen vorhanden),
    Kopplungstest (alle Kontraste mit S = aus), Gesamt-Compound bei K = 2,
    Kälte als Dosis (orthogonale Polynome über d = 0/11,5/15 K), A × K × S, Varianzanteile,
    Platzhalter-Test (Verteilung von Δ_pseudo aus pseudo_01…20), Y5c als Haupteffekt über alle Zellen.

Aufruf: .venv/bin/python validierung/07_auswertung_v2.py --teil2 https://osf.io/XXXXX/ [--rauchtest]
Ausgaben (ergebnisse/): v2_designA_primaer.csv, v2_designA_sekundaer.csv, v2_designA_beschreibend.csv,
                        v2_designA_platzhalter.csv, v2_designA_varianz.csv
"""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent.parent
VAL = ORDNER / "validierung"
ERG = ORDNER / "ergebnisse"

STRESSOREN = ["K", "W", "H", "N", "M", "A"]          # F gestrichen (Teil 2)
DELTA = {"Y1": 2.0, "Y2": 4.612657310628424}          # Teil 2, Abschnitt 2 (Y1 in Prozentpunkten)
ALPHA_PRIMAER = 0.0125
B = 10_000
# Orthogonale Polynome über die echte Temperaturabsenkung d = 0 / 11,5 / 15 K (Teil 1, 6.3)
POLY = {"linear": np.array([-1.0, 0.302, 0.698]), "quadratisch": np.array([0.233, -1.0, 0.767])}


def zellname(**st):
    """Zellname wie in 06_hauptlauf_v2.py (Reihenfolge K W H N M A S)."""
    voll = {"K": 0, "W": 0, "H": 0, "N": 0, "M": 0, "A": 0, "S": 1, **st}
    return "".join(f"{k}{voll[k]}" for k in ["K", "W", "H", "N", "M", "A", "S"])


def intervall(d, stufe, rng):
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    n = len(d)
    a = (1 - stufe) / 2
    m = rng.choice(d, (B, n)).mean(1)
    lo, hi = np.quantile(m, [a, 1 - a])
    mcse = d.std(ddof=1) / np.sqrt(n)
    from statistics import NormalDist
    z = NormalDist().inv_cdf(1 - a)
    bn, bb = 2 * z * mcse, hi - lo
    if abs(bb - bn) > 0.1 * max(bb, bn) and bn > bb:
        lo, hi = d.mean() - z * mcse, d.mean() + z * mcse
    return float(d.mean()), float(lo), float(hi), float(mcse), n


def entscheidung(lo, hi, delta):
    if lo > delta:
        return "bestätigt"
    if lo > -delta and hi < delta:
        return "widerlegt: kein überproportionaler Compound-Effekt"
    if hi < -delta:
        return "umgekehrt: Gruppe trägt weniger"
    if lo > 0:
        return "nachweisbar, aber unter der Mindestrelevanz"
    return "unklar"


def versiegelung_pruefen(dateien):
    soll = {}
    for z in (VAL / "hauptlauf_v2_versiegelt.sha256").read_text(encoding="utf-8").splitlines():
        if z and not z.startswith("#"):
            h, p = z.split(maxsplit=1)
            soll[Path(p).name] = h
    for p in dateien:
        ist = hashlib.sha256(p.read_bytes()).hexdigest()
        if soll.get(p.name) != ist:
            sys.exit(f"SHA-256 von {p.name} stimmt nicht mit der Versiegelung überein – Abbruch.")


def main():
    ap = argparse.ArgumentParser(description="Auswertung Design A (Präregistrierung V2)")
    ap.add_argument("--teil2", required=True, help="Link der registrierten Teil-2-Registrierung auf OSF")
    ap.add_argument("--rauchtest", action="store_true", help="nur Rauchtest-Dateien (Funktionsprüfung)")
    args = ap.parse_args()
    if not args.teil2.startswith("https://osf.io/"):
        sys.exit("--teil2 muss ein OSF-Link sein (Teil 2 zuerst registrieren).")
    endung = "_rauchtest" if args.rauchtest else ""
    roh = VAL / f"hauptlauf_v2_laeufe{endung}.csv.gz"
    if not args.rauchtest:
        versiegelung_pruefen([roh])
    gr = pd.read_csv(roh)
    gr = gr[gr.teil == "alle"].copy()
    for spalte in ("Y1", "Y1_ohne_info"):
        if spalte in gr:
            gr[spalte] = gr[spalte] * 100.0          # Anteil → Prozentpunkte
    rng = np.random.default_rng(20261220)

    def wert(mass, gruppe, **st):
        d = gr[(gr.zelle == zellname(**st)) & (gr.gruppe == gruppe)]
        return d.set_index("seed")[mass]

    def ic(mass, gruppe, k=1, s=1):
        alle = {f: 1 for f in STRESSOREN}
        alle["K"] = k
        r0 = wert(mass, gruppe, S=s)
        summe = sum(wert(mass, gruppe, **{f: (k if f == "K" else 1)}, S=s) - r0 for f in STRESSOREN)
        return (wert(mass, gruppe, **alle, S=s) - r0) - summe

    # --- primär -------------------------------------------------------------------------------
    prim = []
    for nr, mass in (("H-A1", "Y1"), ("H-A2", "Y2")):
        d = ic(mass, "G1") - ic(mass, "mitte")
        mw, lo, hi, mcse, n = intervall(d.values, 1 - ALPHA_PRIMAER, rng)
        prim.append({"hypothese": nr, "mass": mass, "delta_schwelle": DELTA[mass], "Delta": mw,
                     "ki_unten": lo, "ki_oben": hi, "stufe": 1 - ALPHA_PRIMAER, "mcse": mcse, "n": n,
                     "IC_G1": float(ic(mass, "G1").mean()), "IC_mitte": float(ic(mass, "mitte").mean()),
                     "entscheidung": entscheidung(lo, hi, DELTA[mass])})
    prim = pd.DataFrame(prim)
    ERG.mkdir(exist_ok=True)
    prim.to_csv(ERG / f"v2_designA_primaer{endung}.csv", index=False, float_format="%.4f")

    # --- sekundär: S-A1 (Holm in Intervallen, Gatekeeping je Maß) und S-A2 -------------------
    sek = []
    for mass in ("Y1", "Y2"):
        entschieden = prim.loc[prim.mass == mass, "entscheidung"].iloc[0] not in (
            "unklar", "nachweisbar, aber unter der Mindestrelevanz")
        kand = []
        for g in ("G2", "G3", "G4"):
            d = (ic(mass, g) - ic(mass, "mitte")).values
            kand.append((g, d))
        # Reihenfolge nach Abstand des 95-%-Intervalls zu δ (größter Abstand zuerst)
        def abstand(d):
            mw, lo, hi, _, _ = intervall(d, 0.95, rng)
            return max(lo - DELTA[mass], -DELTA[mass] - hi, DELTA[mass] - max(abs(lo), abs(hi)))
        kand.sort(key=lambda x: -abstand(x[1]))
        offen = 6
        for g, d in kand:
            stufe = 1 - 0.05 / offen
            mw, lo, hi, mcse, n = intervall(d, stufe, rng)
            e = entscheidung(lo, hi, DELTA[mass]) if entschieden else "nicht ausgewertet (Gatekeeping)"
            sek.append({"familie": "S-A1", "gruppe": g, "mass": mass, "Delta": mw, "ki_unten": lo,
                        "ki_oben": hi, "stufe": stufe, "mcse": mcse, "entscheidung": e})
            if entschieden and e in ("unklar", "nachweisbar, aber unter der Mindestrelevanz"):
                break                       # Holm: ab der ersten nicht entschiedenen Hypothese Stopp
            offen -= 1
    for i, mass in enumerate(sorted(("Y1", "Y2"))):
        def ka(g):
            return (wert(mass, g, K=1, A=1) - wert(mass, g, K=1) - wert(mass, g, A=1) + wert(mass, g))
        d = (ka("G1") - ka("mitte")).values
        stufe = 1 - 0.05 / (2 - i)
        mw, lo, hi, mcse, n = intervall(d, stufe, rng)
        sek.append({"familie": "S-A2", "gruppe": "G1−Mitte", "mass": mass, "Delta": mw, "ki_unten": lo,
                    "ki_oben": hi, "stufe": stufe, "mcse": mcse, "entscheidung": entscheidung(lo, hi, DELTA[mass])})
    pd.DataFrame(sek).to_csv(ERG / f"v2_designA_sekundaer{endung}.csv", index=False, float_format="%.4f")

    # --- beschreibend -------------------------------------------------------------------------
    besch = []
    for mass in ("Y1", "Y2", "Y1_ohne_info"):
        if mass not in gr:
            continue
        for g in ("stadt", "G1", "G2", "G3", "G4", "mitte"):
            for name, kwargs in (("IC K1 S an", {}), ("IC K1 S aus", {"s": 0}), ("IC K2 S an", {"k": 2})):
                mw, lo, hi, mcse, n = intervall(ic(mass, g, **kwargs).values, 0.95, rng)
                besch.append({"groesse": name, "gruppe": g, "mass": mass, "wert": mw, "ki_unten": lo,
                              "ki_oben": hi, "mcse": mcse})
            # Kälte als Dosis (R0-Linie, S an)
            stufen = np.column_stack([wert(mass, g, K=k).values for k in (0, 1, 2)])
            for pname, c in POLY.items():
                mw, lo, hi, mcse, n = intervall(stufen @ c, 0.95, rng)
                besch.append({"groesse": f"Kälte {pname}", "gruppe": g, "mass": mass, "wert": mw,
                              "ki_unten": lo, "ki_oben": hi, "mcse": mcse})
            # A × K × S (additiv, K = 1)
            def zelle(a, k, s):
                return wert(mass, g, A=a, K=k, S=s)
            aks = sum(((-1) ** (3 - a - k - s)) * zelle(a, k, s) for a in (0, 1) for k in (0, 1) for s in (0, 1))
            mw, lo, hi, mcse, n = intervall(aks.values, 0.95, rng)
            besch.append({"groesse": "A×K×S additiv", "gruppe": g, "mass": mass, "wert": mw,
                          "ki_unten": lo, "ki_oben": hi, "mcse": mcse})
    # Y5c nur als Haupteffekt über alle Zellen je Gruppe
    for g in ("stadt", "G1", "G2", "G3", "G4", "mitte"):
        d = gr[gr.gruppe == g]
        for f in STRESSOREN + ["S"]:
            hoch = d[d[f] >= 1].groupby("seed")["Y5c"].mean()
            tief = d[d[f] == 0].groupby("seed")["Y5c"].mean()
            mw, lo, hi, mcse, n = intervall((hoch - tief).values, 0.95, rng)
            besch.append({"groesse": f"Y5c Haupteffekt {f}", "gruppe": g, "mass": "Y5c", "wert": mw,
                          "ki_unten": lo, "ki_oben": hi, "mcse": mcse})
    pd.DataFrame(besch).to_csv(ERG / f"v2_designA_beschreibend{endung}.csv", index=False, float_format="%.4f")

    # --- Platzhalter-Test -----------------------------------------------------------------------
    pseudo = sorted(g for g in gr.gruppe.unique() if str(g).startswith("pseudo_"))
    pz = []
    for mass in ("Y1", "Y2"):
        echt = float((ic(mass, "G1") - ic(mass, "mitte")).mean())
        werte = [float((ic(mass, p) - ic(mass, "mitte")).mean()) for p in pseudo]
        for p, w in zip(pseudo, werte):
            pz.append({"mass": mass, "gruppe": p, "Delta_pseudo": w})
        pz.append({"mass": mass, "gruppe": "G1 (echt)", "Delta_pseudo": echt,
                   "rang_unter_pseudo": int(sum(w >= echt for w in werte))})
    pd.DataFrame(pz).to_csv(ERG / f"v2_designA_platzhalter{endung}.csv", index=False, float_format="%.4f")

    # --- Varianzanteile (Haupteffekte und Zweifach-Wechselwirkungen, beschreibend) ---------------
    var = []
    faktoren = STRESSOREN + ["S"]
    for mass in ("Y1", "Y2"):
        for g in ("stadt", "G1"):
            d = gr[gr.gruppe == g]
            gesamt = ((d[mass] - d[mass].mean()) ** 2).sum()
            zm = d.groupby("zelle")[mass].transform("mean")
            for f in faktoren:
                ss = (d.groupby(f)[mass].transform("mean") - d[mass].mean()).pow(2).sum()
                var.append({"mass": mass, "gruppe": g, "quelle": f, "anteil": ss / gesamt})
            var.append({"mass": mass, "gruppe": g, "quelle": "zwischen Seeds (innerhalb Zelle)",
                        "anteil": ((d[mass] - zm) ** 2).sum() / gesamt})
    pd.DataFrame(var).to_csv(ERG / f"v2_designA_varianz{endung}.csv", index=False, float_format="%.4f")

    print(prim.to_string(index=False))
    print(f"Teil 2: {args.teil2}")


if __name__ == "__main__":
    main()
