"""H-B2-Sensitivität (Nachtrag 2b): Gerade gegen einen Knick, Kreuzvalidierung über Seeds.
ALLE DATEN SIMULIERT. Beschreibend. Zugesagt in Nachtrag 2b, in 10_modulb_auswertung_v2.py nicht gerechnet
und am 26.12.2026 nachgeholt (Abweichung 25). Skript 10 bleibt wegen des registrierten Hashes unverändert.

Je Durchgang wird ein Seed weggelassen. Beide Modelle werden an der mittleren Kurve IE_G1(α) der übrigen
Seeds geschätzt (21 Stufen, R0 bzw. alle an, geklumpt, Arm 1) und sagen die Kurve des weggelassenen Seeds
vorher. Maß: mittlerer quadratischer Fehler (h²), Differenz Gerade − Knick mit 95-%-Bootstrap-Intervall.

Ausgabe: validierung/modulB/modulb_linear_gegen_knick.csv
Aufruf:  .venv/bin/python validierung/14_modulb_linear_knick_v2.py
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

VAL = Path(__file__).resolve().parent
ROH = VAL / "modulb_hauptlauf_laeufe.csv.gz"


def basis(x, psi=None):
    spalten = [np.ones_like(x), x]
    if psi is not None:
        spalten.append(np.maximum(0, x - psi))
    return np.column_stack(spalten)


def gerade(x, y):
    b = np.linalg.lstsq(basis(x), y, rcond=None)[0]
    return basis(x) @ b


def knick(x, y):
    """Wie knick_fit in Skript 10: Gitter für ψ von 0,05 bis 0,95."""
    best = None
    for psi in np.arange(0.05, 0.951, 0.01):
        X = basis(x, psi)
        p = X @ np.linalg.lstsq(X, y, rcond=None)[0]
        sse = ((p - y) ** 2).sum()
        if best is None or sse < best[0]:
            best = (sse, p)
    return best[1]


def main():
    soll = {Path(p).name: h for h, p in (z.split(maxsplit=1) for z in
            (VAL / "modulb_hauptlauf_versiegelt.sha256").read_text().splitlines() if z and not z.startswith("#"))}
    if soll.get(ROH.name) != hashlib.sha256(ROH.read_bytes()).hexdigest():
        sys.exit("SHA-256 der Rohläufe stimmt nicht – Abbruch.")
    d = pd.read_csv(ROH, keep_default_na=False, na_values=[""], low_memory=False)
    d["wege_aus"] = d.wege_aus.fillna("").astype(str)
    d = d[(d.teil == "ohne_bbk") & (d.gruppe == "G1") & (d.verteilung == "geklumpt") & (d.arm == 1)
          & (d.wege_aus == "") & (d.buendel == "alles")]
    x = np.round(np.arange(0, 1.0001, 0.05), 2)
    rng = np.random.default_rng(20261226)
    zeilen = []
    for last in ("R0", "alle_an"):
        t = d[d["last"] == last].assign(a=lambda t: t.alpha.astype(float).round(2))
        k = t.pivot_table(index="seed", columns="a", values="Y2")[x]
        k = k.sub(k[0.10], axis=0).to_numpy()
        f = {"gerade": [], "knick": []}
        for i in range(len(k)):
            rest = np.delete(k, i, axis=0).mean(0)
            for name, modell in (("gerade", gerade), ("knick", knick)):
                f[name].append(((k[i] - modell(x, rest)) ** 2).mean())
        g, n = np.array(f["gerade"]), np.array(f["knick"])
        boot = rng.choice(g - n, (10_000, len(g))).mean(1)
        m = k.mean(0)
        zeilen.append({"last": last, "seeds": len(k), "mse_gerade": g.mean(), "mse_knick": n.mean(),
                       "differenz": (g - n).mean(), "ki_unten": np.quantile(boot, 0.025),
                       "ki_oben": np.quantile(boot, 0.975), "seeds_knick_besser": int((g > n).sum()),
                       "groesste_abweichung_gerade_h": np.abs(gerade(x, m) - m).max(),
                       "groesste_abweichung_knick_h": np.abs(knick(x, m) - m).max(),
                       "r2_gerade_mittlere_kurve": 1 - ((gerade(x, m) - m) ** 2).sum() / ((m - m.mean()) ** 2).sum()})
    aus = pd.DataFrame(zeilen)
    aus.to_csv(VAL / "modulB" / "modulb_linear_gegen_knick.csv", index=False, float_format="%.4f")
    print(aus.round(4).T.to_string())


if __name__ == "__main__":
    main()
