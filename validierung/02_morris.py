"""Punkt 5a: Globale Sensitivitätsanalyse, Stufe 1 – Morris-Elementareffekte.

ALLE Werte sind SIMULIERT (simulierte Befragte, synthetische Bevölkerung). Die Faktoren sind
gesetzte Annahmen (validierung/faktoren.py, präregistriert in report/validierung.md).

Was ist ein Elementareffekt?
  Man ändert EINE Annahme um einen festen Sprung Δ (hier 2/3 ihres Bereichs) und schaut,
  wie sehr sich eine Zielgröße ändert: EE = (y(x + Δ·e_i) − y(x)) / Δ. Das macht man an
  vielen zufälligen Startpunkten ("Trajektorien": ein Faktor nach dem anderen wird
  verändert, k Faktoren -> k + 1 Läufe je Trajektorie).
    μ*  = Mittel der |EE|  -> wie WICHTIG ist der Faktor insgesamt?
    σ   = Streuung der EE  -> hängt die Wirkung von den anderen Faktoren ab
                              (Wechselwirkung) oder ist sie nichtlinear?
  Quelle: Morris (1991), Technometrics 33(2), 161–174; μ* nach Campolongo, Cariboni &
  Saltelli (2007), Environmental Modelling & Software 22(10), 1509–1518 (DOIs nicht geprüft).

Stochastik: Alle Läufe einer Trajektorie nutzen denselben Seed (Common Random Numbers), so
misst EE die Wirkung der Annahme und nicht den Zufall. Zusätzlich 20 Läufe am Grundpunkt:
deren Streuung (SD) zeigt, wie groß der reine Zufall ist ("Rauschen").

Konvergenz: Rangfolge nach μ* mit der ersten Hälfte der Trajektorien gegen alle (Spearman)
und Bootstrap-Intervalle (über Trajektorien) für μ*.

Ausgabe: validierung/morris_laeufe.csv, morris_ergebnisse.csv, V2_morris.png
Aufruf:  .venv/bin/python validierung/02_morris.py               (r = 20, 360 + 20 Läufe)
         .venv/bin/python validierung/02_morris.py --gitter --schnell   (Rauchtest)
"""
import time

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from gemeinsam import VAL, argumente, modus_setzen, viele_laeufe, fussnote
from faktoren import FAKTOREN, ZIELE, ZIEL_TEXT, wert, einstellungen

STUFEN = 4                       # Werte je Faktor: 0, 1/3, 2/3, 1
DELTA = STUFEN / (2 * (STUFEN - 1))   # = 2/3 (Standardwahl nach Morris)


def trajektorien(r, k, rng):
    """r Trajektorien mit je k+1 Punkten im Einheitswürfel [0,1]^k.
    Start auf dem Gitter {0, 1/3, 2/3, 1}; dann wird jeder Faktor in zufälliger Reihenfolge
    genau einmal um ±Δ verschoben (+Δ, wenn das im Würfel bleibt, sonst −Δ)."""
    stufen = np.arange(STUFEN) / (STUFEN - 1)
    alle = []
    for _ in range(r):
        x = rng.choice(stufen, k)
        punkte, reihenfolge = [x.copy()], rng.permutation(k)
        for i in reihenfolge:
            x = x.copy()
            x[i] = x[i] + DELTA if x[i] + DELTA <= 1 + 1e-9 else x[i] - DELTA
            punkte.append(x)
        alle.append((np.array(punkte), reihenfolge))
    return alle


def main():
    ap = argumente(__doc__)
    ap.add_argument("--r", type=int, default=20, help="Anzahl Trajektorien")
    args = ap.parse_args()
    text = modus_setzen(args)
    r = 4 if args.schnell else args.r
    k = len(FAKTOREN)
    rng = np.random.default_rng(6923)
    trajs = trajektorien(r, k, rng)

    aufgaben = []
    for t, (punkte, _) in enumerate(trajs):
        for j, u in enumerate(punkte):
            sz, mk = einstellungen([wert(f, ui) for f, ui in zip(FAKTOREN, u)])
            aufgaben.append((sz, mk, 1000 + t, ("traj", t, j)))
    # Rauschen: Grundpunkt (alle Faktoren auf Basiswert) mit verschiedenen Seeds
    n_rausch = 4 if args.schnell else 20
    sz0, mk0 = einstellungen([f["basis"] for f in FAKTOREN])
    for s in range(n_rausch):
        aufgaben.append((sz0, mk0, 5000 + s, ("basis", s, 0)))

    t0 = time.time()
    print(f"{len(aufgaben)} Läufe ({text}) …")
    ergebnisse = viele_laeufe(aufgaben)
    print(f"fertig nach {time.time() - t0:.0f} s")

    zeilen = []
    for (kennung, df, n), a in zip(ergebnisse, aufgaben):
        art, t, j = kennung
        z = {"art": art, "trajektorie": t, "punkt": j, "seed": a[2]}
        if art == "traj":
            u = trajs[t][0][j]
            z.update({f"u_{i}": u[i] for i in range(k)})
        z.update({ziel: fn(df) for ziel, fn in ZIELE.items()})
        zeilen.append(z)
    laeufe = pd.DataFrame(zeilen)
    endung = "_rauchtest" if (args.schnell or args.gitter) else ""
    laeufe.to_csv(VAL / f"morris_laeufe{endung}.csv", index=False)

    # Elementareffekte je Trajektorie, Faktor und Ziel
    ee = {ziel: np.full((r, k), np.nan) for ziel in ZIELE}
    for t, (punkte, reihenfolge) in enumerate(trajs):
        tl = laeufe[(laeufe.art == "traj") & (laeufe.trajektorie == t)].sort_values("punkt")
        for ziel in ZIELE:
            y = tl[ziel].to_numpy()
            for schritt, i in enumerate(reihenfolge):
                du = punkte[schritt + 1][i] - punkte[schritt][i]      # ±Δ (im Einheitswürfel)
                ee[ziel][t, i] = (y[schritt + 1] - y[schritt]) / du
    basis = laeufe[laeufe.art == "basis"]

    boot_rng = np.random.default_rng(1)
    tabelle = []
    for ziel in ZIELE:
        e = ee[ziel]
        mu_stern = np.nanmean(np.abs(e), 0)
        # Bootstrap über Trajektorien -> 95-%-Intervall für μ*
        boot = np.array([np.nanmean(np.abs(e[boot_rng.integers(0, r, r)]), 0) for _ in range(1000)])
        haelfte = np.nanmean(np.abs(e[: r // 2]), 0)
        rho = spearmanr(haelfte, mu_stern).statistic if r >= 4 else np.nan
        rauschen = float(basis[ziel].std(ddof=1))
        for i, f in enumerate(FAKTOREN):
            tabelle.append({"ziel": ziel, "faktor": f["name"], "mu_stern": mu_stern[i],
                            "mu_stern_lo": np.percentile(boot[:, i], 2.5), "mu_stern_hi": np.percentile(boot[:, i], 97.5),
                            "mu": np.nanmean(e[:, i]), "sigma": np.nanstd(e[:, i], ddof=1),
                            # μ* ist die Änderung je GANZEM Bereich; Δ-Sprung = 2/3 davon
                            "rang": 0, "spearman_halb_gegen_alle": rho,
                            "rauschen_sd_basis": rauschen, "basis_mittel": float(basis[ziel].mean()),
                            "trajektorien": r})
    tab = pd.DataFrame(tabelle)
    tab["rang"] = tab.groupby("ziel")["mu_stern"].rank(ascending=False, method="min").astype(int)
    tab = tab.sort_values(["ziel", "rang"])
    tab.to_csv(VAL / f"morris_ergebnisse{endung}.csv", index=False)
    for ziel in ZIELE:
        tz = tab[tab.ziel == ziel]
        print(f"\n{ZIEL_TEXT[ziel]}  (Rauschen SD {tz.rauschen_sd_basis.iloc[0]:.4f}, "
              f"Spearman halb/alle {tz.spearman_halb_gegen_alle.iloc[0]:.2f})")
        print(tz[["faktor", "mu_stern", "mu_stern_lo", "mu_stern_hi", "sigma"]].head(6).round(4).to_string(index=False))
    abbildung(tab, VAL / f"V2_morris{endung}.png", text)


def abbildung(tab, pfad, text):
    """μ*-σ-Diagramm je Zielgröße (Morris-Standardgrafik) + Balken der Top-Faktoren."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ziele = list(ZIELE)
    fig, achsen = plt.subplots(1, len(ziele), figsize=(4.2 * len(ziele), 5.2))
    for ax, ziel in zip(achsen, ziele):
        tz = tab[tab.ziel == ziel].sort_values("mu_stern")
        rausch = tz.rauschen_sd_basis.iloc[0]
        y = np.arange(len(tz))
        ax.barh(y, tz.mu_stern, color="#4a6fa5", alpha=0.85)
        ax.errorbar(tz.mu_stern, y, xerr=[tz.mu_stern - tz.mu_stern_lo, tz.mu_stern_hi - tz.mu_stern],
                    fmt="none", ecolor="black", lw=0.8)
        ax.axvline(rausch, color="#c62828", ls="--", lw=1)
        ax.set_yticks(y)
        ax.set_yticklabels(tz.faktor, fontsize=7)
        ax.set_title(ZIEL_TEXT[ziel], fontsize=9)
        ax.set_xlabel("μ* (Änderung über den ganzen Bereich)", fontsize=7)
        ax.tick_params(axis="x", labelsize=7)
    achsen[0].text(0.0, -0.13, "rot gestrichelt: Zufallsstreuung (SD am Grundpunkt); Linien: 95-%-Bootstrap",
                   transform=achsen[0].transAxes, fontsize=7)
    fig.suptitle("Morris-Screening: Welche gesetzten Annahmen bewegen die Ergebnisse? (Grundszenario)", fontsize=11)
    fig.text(0.01, 0.005, fussnote(text), fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(pfad, dpi=150)
    plt.close(fig)
    print("Abbildung:", pfad)


if __name__ == "__main__":
    main()
