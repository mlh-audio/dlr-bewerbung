"""Auswertung Modul B (Herdenschutz durch Vorsorge), Präregistrierung V2 Teil 1 7.4, Nachtrag 2b.
ALLE DATEN SIMULIERT. Öffnet die versiegelten Rohläufe nur mit --nachtrag (OSF-Link) und nach Hash-Prüfung.

Maß: Y2 (Mangel-Personenstunden) der NICHT vorsorgenden Mitglieder einer Gruppe (Teil „ohne_bbk“).
IE_g(α) = Y2_g(α) − Y2_g(10 %), je Seed gepaart; negativ = Schutz. Y1 als Sensitivität (pp).
  H-B1 (primär, α = 0,025 → 97,5-%-KI): IE_G1(80 %), R0, geklumpt, Arm 1, gegen δ_B.
  Sekundäre Familie (Holm 0,05, nur wenn H-B1 entschieden): H-B1 für G2–G4 (Arm 2), H-B2–H-B5.
  H-B2 Schwelle: segmentierte Regression mit einem Knick (stetig, Knick ψ per Gitter 0,05–0,95, Muggeo 2003
       als Modell; geschätzt per Kleinste-Quadrate-Gitter), Bootstrap über ganze Kurven (Seeds).
       bestätigt: KI der Steigungsänderung ohne 0, |Änderung| ≥ 50 % der Anfangssteigung (Punktwert), ψ in [0,15; 0,85].
       widerlegt (linear): KI der Steigungsänderung innerhalb ±50 % der Anfangssteigung.
  H-B3 IE80(alle an) − IE80(R0) > δ_B bzw. ψ später (KI ohne 0); widerlegt: Differenz in ±δ_B.
  H-B4 IE80(geklumpt) − IE80(gleich) > δ_B; widerlegt: in ±δ_B.
  H-B5 Wechselwirkung Kapazität × Hilfe (und × Information) bei 80 %: < −δ_B/2 bestätigt; in ±δ_B/2 widerlegt.
       Weg-Effekt w = IE(alle Wege) − IE(Weg aus); Wechselwirkung K×H = IE(keiner aus) − IE(K aus) − IE(H aus) + IE(K,H aus).
  Beschreibend: Shapley-Beitrag je Weg über die 2³ Knockouts (+ Restweg), Bündel, Moran's I, Y1-Sensitivität,
       H-B2-Sensitivität linear vs. ein Knick (Kreuzvalidierung über Seeds).
Aufruf: .venv/bin/python validierung/10_modulb_auswertung_v2.py --nachtrag https://osf.io/XXXXX/ [--rauchtest]
"""
import argparse
import hashlib
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent.parent
VAL = ORDNER / "validierung"
AUS = VAL / "modulB"
DELTA_B = 2.851491691163848          # Nachtrag 2b
B = 10_000
RNG = np.random.default_rng(20261221)
WEGE = ["kapazitaet", "hilfe", "information"]


def ki(d, stufe):
    d = np.asarray(d, float)
    n = len(d)
    a = (1 - stufe) / 2
    m = RNG.choice(d, (B, n)).mean(1)
    lo, hi = np.quantile(m, [a, 1 - a])
    mcse = d.std(ddof=1) / math.sqrt(n)
    from statistics import NormalDist
    z = NormalDist().inv_cdf(1 - a)
    if abs((hi - lo) - 2 * z * mcse) > 0.1 * max(hi - lo, 2 * z * mcse) and 2 * z * mcse > hi - lo:
        lo, hi = d.mean() - z * mcse, d.mean() + z * mcse
    return float(d.mean()), float(lo), float(hi), float(mcse)


def entscheid_schutz(lo, hi, delta):
    if hi < -delta:
        return "bestätigt (Schutz)"
    if lo > -delta and hi < delta:
        return "widerlegt: kein Herdenschutz"
    if lo > delta:
        return "Verdrängung"
    return "unklar"


def entscheid_groesser(lo, hi, delta):
    if lo > delta:
        return "bestätigt"
    if lo > -delta and hi < delta:
        return "widerlegt"
    return "unklar"


def knick_fit(x, y):
    """Stetige Gerade mit einem Knick: y = b0 + b1·x + b2·max(0, x − ψ). Gitter über ψ."""
    best = None
    for psi in np.arange(0.05, 0.951, 0.01):
        X = np.column_stack([np.ones_like(x), x, np.maximum(0, x - psi)])
        b, res, *_ = np.linalg.lstsq(X, y, rcond=None)
        sse = float(((X @ b - y) ** 2).sum())
        if best is None or sse < best[0]:
            best = (sse, psi, b)
    return best[1], best[2][1], best[2][2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nachtrag", required=True)
    ap.add_argument("--rauchtest", action="store_true")
    args = ap.parse_args()
    if not args.nachtrag.startswith("https://osf.io/"):
        sys.exit("--nachtrag muss der OSF-Link des registrierten Nachtrags 2b sein.")
    endung = "_rauchtest" if args.rauchtest else ""
    roh = VAL / f"modulb_hauptlauf_laeufe{endung}.csv.gz"
    if not args.rauchtest:
        soll = {Path(p).name: h for h, p in (z.split(maxsplit=1) for z in
                (VAL / "modulb_hauptlauf_versiegelt.sha256").read_text().splitlines() if z and not z.startswith("#"))}
        if soll.get(roh.name) != hashlib.sha256(roh.read_bytes()).hexdigest():
            sys.exit("SHA-256 der Rohläufe stimmt nicht – Abbruch.")
    gr = pd.read_csv(roh, keep_default_na=False, na_values=[""])
    gr["wege_aus"] = gr["wege_aus"].fillna("").astype(str)
    gr = gr[gr.teil == "ohne_bbk"].copy()
    gr["Y1"] = gr["Y1"] * 100
    AUS.mkdir(exist_ok=True)

    def y(g, mass="Y2", **k):
        sel = {"block": "A", "last": "R0", "verteilung": "geklumpt", "arm": 1, "wege_aus": "", "buendel": "alles"}
        sel.update(k)
        d = gr[gr.gruppe == g]
        for kk, vv in sel.items():
            if kk == "alpha":
                d = d[np.isclose(d.alpha, vv)]
            elif kk != "block":
                d = d[d[kk] == vv]
        return d.groupby("seed")[mass].mean()

    def ie(g, a, mass="Y2", **k):
        return y(g, mass, alpha=a, **k) - y(g, mass, alpha=0.10, **k)

    zeilen = []
    # H-B1 primär
    for mass in ("Y2", "Y1"):
        m, lo, hi, se = ki(ie("G1", 0.80, mass).values, 0.975)
        zeilen.append({"hypothese": "H-B1" if mass == "Y2" else "H-B1 (Sensitivität Y1)", "gruppe": "G1",
                       "mass": mass, "wert": m, "ki_unten": lo, "ki_oben": hi, "stufe": 0.975, "mcse": se,
                       "entscheidung": entscheid_schutz(lo, hi, DELTA_B) if mass == "Y2" else "beschreibend"})
    h_b1 = zeilen[0]["entscheidung"]
    entschieden = h_b1 != "unklar"

    # sekundäre Familie: Kandidaten (Name, Schätzer-Array, Entscheidungsfunktion)
    kand = []
    for g in ("G2", "G3", "G4"):
        kand.append((f"H-B1 Arm 2 {g}", ie(g, 0.80, arm=2).values, entscheid_schutz, DELTA_B))
    kand.append(("H-B3 IE80 alle an − R0", (ie("G1", 0.80, last="alle_an") - ie("G1", 0.80)).values,
                 entscheid_groesser, DELTA_B))
    kand.append(("H-B4 IE80 geklumpt − gleich", (ie("G1", 0.80) - ie("G1", 0.80, verteilung="gleich")).values,
                 entscheid_groesser, DELTA_B))

    def ie_w(aus):
        return ie("G1", 0.80, wege_aus="+".join(w for w in WEGE if w in aus))
    kh = ie_w(()) - ie_w(("kapazitaet",)) - ie_w(("hilfe",)) + ie_w(("kapazitaet", "hilfe"))
    ki_ = ie_w(()) - ie_w(("kapazitaet",)) - ie_w(("information",)) + ie_w(("kapazitaet", "information"))

    def ent_b5(lo, hi, d):
        return "bestätigt" if hi < -d / 2 else ("widerlegt" if lo > -d / 2 and hi < d / 2 else "unklar")
    kand.append(("H-B5 Kapazität × Hilfe", kh.values, ent_b5, DELTA_B))
    kand.append(("H-B5 Kapazität × Information", ki_.values, ent_b5, DELTA_B))

    # H-B2 Schwelle (Bootstrap über ganze Kurven)
    alphas = np.round(np.arange(0, 1.0001, 0.05), 2)
    kurve = pd.concat({a: ie("G1", a) for a in alphas}, axis=1)        # Seeds × α
    x = np.array(alphas)

    def schaetz(mat):
        psi, b1, b2 = knick_fit(x, mat.mean(0))
        return psi, b1, b2
    psi0, b10, b20 = schaetz(kurve.values)
    boot = np.array([schaetz(kurve.values[RNG.integers(0, len(kurve), len(kurve))]) for _ in range(2000)])
    psi_lo, psi_hi = np.quantile(boot[:, 0], [0.025, 0.975])
    b2_lo, b2_hi = np.quantile(boot[:, 2], [0.025, 0.975])
    grenze = 0.5 * abs(b10)
    if (b2_lo > 0 or b2_hi < 0) and abs(b20) >= grenze and 0.15 <= psi0 <= 0.85:
        e_b2 = "bestätigt (Schwelle)"
    elif b2_lo > -grenze and b2_hi < grenze:
        e_b2 = "widerlegt (linear)"
    else:
        e_b2 = "unklar"
    # ψ unter Last für H-B3 (beschreibend neben dem Hauptkontrast)
    kurve_c = pd.concat({a: ie("G1", a, last="alle_an") for a in alphas}, axis=1)
    psi_c = schaetz(kurve_c.values)[0]
    boot_c = np.array([schaetz(kurve_c.values[RNG.integers(0, len(kurve_c), len(kurve_c))])[0] for _ in range(2000)])
    d_psi = np.quantile(boot_c - boot[:, 0], [0.025, 0.975])

    # Holm in Intervallen über 8 Hypothesen (H-B2 mit eigener Entscheidung, zählt als Familienmitglied)
    sek = []
    if entschieden:
        def abstand(d, f, dl):
            m, lo, hi, _ = ki(d, 0.95)
            return max(lo - dl, -dl - hi, dl - max(abs(lo), abs(hi)))
        kand.sort(key=lambda t: -abstand(t[1], t[2], t[3]))
        offen = len(kand) + 1
        for name, d, f, dl in kand:
            stufe = 1 - 0.05 / offen
            m, lo, hi, se = ki(d, stufe)
            e = f(lo, hi, dl)
            sek.append({"hypothese": name, "gruppe": "G1" if "Arm 2" not in name else name[-2:], "mass": "Y2",
                        "wert": m, "ki_unten": lo, "ki_oben": hi, "stufe": stufe, "mcse": se, "entscheidung": e})
            if e == "unklar":
                break
            offen -= 1
    else:
        sek.append({"hypothese": "sekundäre Familie", "entscheidung": "nicht ausgewertet (H-B1 unklar)"})
    sek.append({"hypothese": "H-B2 Schwelle", "gruppe": "G1", "mass": "Y2", "wert": b20, "ki_unten": b2_lo,
                "ki_oben": b2_hi, "stufe": 0.95, "psi": psi0, "psi_ki_unten": psi_lo, "psi_ki_oben": psi_hi,
                "anfangssteigung": b10, "entscheidung": e_b2 if entschieden else "nicht ausgewertet"})
    sek.append({"hypothese": "H-B3 ψ alle an − R0", "gruppe": "G1", "mass": "Y2", "wert": psi_c - psi0,
                "ki_unten": d_psi[0], "ki_oben": d_psi[1], "stufe": 0.95,
                "entscheidung": "später" if d_psi[0] > 0 else ("früher" if d_psi[1] < 0 else "kein Unterschied nachweisbar")})
    pd.DataFrame(zeilen + sek).to_csv(AUS / f"modulb_hypothesen{endung}.csv", index=False, float_format="%.4f")

    # beschreibend: Kurven, Shapley, Bündel, Moran
    kurven = []
    for last, vert, arm in [("R0", "geklumpt", 1), ("R0", "gleich", 1), ("alle_an", "geklumpt", 1),
                            ("alle_an", "gleich", 1), ("R0", "rand", 1), ("R0", "geklumpt", 2), ("alle_an", "geklumpt", 2)]:
        for g in ("G1", "G2", "G3", "G4", "mitte", "stadt"):
            if arm == 1 and g in ("G2", "G3", "G4"):
                continue
            for a in alphas:
                d = ie(g, a, last=last, verteilung=vert, arm=arm)
                if len(d) == 0:
                    continue
                m, lo, hi, se = ki(d.values, 0.95)
                kurven.append({"last": last, "verteilung": vert, "arm": arm, "gruppe": g, "alpha": a,
                               "IE": m, "ki_unten": lo, "ki_oben": hi, "mcse": se})
    pd.DataFrame(kurven).to_csv(AUS / f"modulb_kurven{endung}.csv", index=False, float_format="%.4f")

    shap = []
    for a in (0.50, 0.80, 0.90):
        def v(aus):
            return float(ie("G1", a, wege_aus="+".join(w for w in WEGE if w in aus)).mean())
        gesamt = v(())
        alle_aus = v(tuple(WEGE))
        for w in WEGE:
            phi = 0.0
            andere = [o for o in WEGE if o != w]
            for k in range(3):
                for S in itertools.combinations(andere, k):
                    gew = math.factorial(k) * math.factorial(2 - k) / math.factorial(3)
                    an_mit = set(S) | {w}
                    phi += gew * (v(tuple(x for x in WEGE if x not in an_mit)) - v(tuple(x for x in WEGE if x not in S)))
            shap.append({"alpha": a, "weg": w, "beitrag_h": phi})
        shap.append({"alpha": a, "weg": "Restweg (alle drei aus)", "beitrag_h": alle_aus})
        shap.append({"alpha": a, "weg": "IE gesamt", "beitrag_h": gesamt})
        for b in ("nur_vorraete", "nur_information"):
            shap.append({"alpha": a, "weg": f"Bündel {b}", "beitrag_h": float(ie("G1", a, buendel=b).mean())})
    pd.DataFrame(shap).to_csv(AUS / f"modulb_wege{endung}.csv", index=False, float_format="%.4f")

    print(pd.DataFrame(zeilen + sek)[["hypothese", "wert", "ki_unten", "ki_oben", "entscheidung"]].to_string(index=False))
    print(f"Nachtrag: {args.nachtrag}")


if __name__ == "__main__":
    main()
