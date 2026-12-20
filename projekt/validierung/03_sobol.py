"""Punkt 5b: Sobol-Indizes für die wichtigsten Faktoren aus dem Morris-Screening.

ALLE Werte sind SIMULIERT (simulierte Befragte, synthetische Bevölkerung).

Was messen Sobol-Indizes?
  Die Ergebnisse schwanken, weil die gesetzten Annahmen unsicher sind. Sobol zerlegt diese
  Varianz:
    S1_i  (erste Ordnung) – Anteil der Varianz, den Faktor i ALLEIN erklärt
    ST_i  (total)         – Anteil, an dem Faktor i beteiligt ist, inkl. Wechselwirkungen
    ST_i − S1_i           – wie viel davon über Wechselwirkungen läuft
  Verfahren: Saltelli-Schema mit zwei Stichprobenmatrizen A, B (quasi-zufällige
  Sobol-Folge) und k Mischmatrizen AB_i; Schätzer für S1 nach Saltelli et al. (2010) und für
  ST nach Jansen (1999) (Saltelli et al. 2010, Computer Physics Communications 181(2),
  259–270; DOI nicht geprüft). N·(k + 2) Läufe.

Faktorauswahl: die 5 Faktoren mit dem größten μ* (Morris), gemittelt über die normierten
Ränge der Zielgrößen Versorgungsgrad, ≥ 12 h unversorgt und Leuchtturm-Last. Alle anderen
Faktoren bleiben auf dem Grundwert.

Stochastik: Jede Zeile j (A_j, B_j, AB_i,j) nutzt denselben Seed (Common Random Numbers).
Der Zufall steckt trotzdem in der Varianz; darum steht der Anteil des Rauschens (Varianz am
Grundpunkt / Gesamtvarianz) daneben.

Konvergenz: Indizes mit der ersten Hälfte der Zeilen gegen alle Zeilen; 95-%-Bootstrap.

Ausgabe: validierung/sobol_laeufe.csv, sobol_ergebnisse.csv, V3_sobol.png
Aufruf:  .venv/bin/python validierung/03_sobol.py            (N = 256 -> 1.792 Läufe)
         .venv/bin/python validierung/03_sobol.py --gitter --schnell

Version 2 (Design S, nach 02_morris.py --v2 mit derselben Lage):
         .venv/bin/python validierung/03_sobol.py --v2 --lage R0     (N = 256, 3 Seeds je Punkt)
  Auswahl: Top 5 nach normiertem μ* über alle Maße Y1/Y2/Y5c (Stadt, G1). Jeder Punkt der
  Sobol-Matrizen wird über --wiederholungen Seeds gemittelt (Standard 3 in V2), damit der Zufall
  die Indizes weniger verdeckt; der verbleibende Zufallsanteil steht als "anteil_rauschen" daneben
  (Varianz des Mittels über die Wiederholungen am Grundpunkt / Gesamtvarianz).
"""
import time

import numpy as np
import pandas as pd
from scipy.stats import qmc

from gemeinsam import VAL, argumente, modus_setzen, viele_laeufe, rechne_v2, fussnote
from faktoren import (FAKTOREN, ZIELE, ZIEL_TEXT, wert, einstellungen,
                      FAKTOREN_V2, ZIEL_TEXT_V2, wert_v2, basis_v2)

AUSWAHL_ZIELE = ["versorgungsgrad", "anteil_luecke_lang", "leuchtturm_last"]
TOP = 5


def faktoren_waehlen(endung, alle=FAKTOREN, auswahl_ziele=AUSWAHL_ZIELE):
    """Top-Faktoren aus den Morris-Ergebnissen (normiertes μ*, Maximum über auswahl_ziele)."""
    m = pd.read_csv(VAL / f"morris_ergebnisse{endung}.csv")
    m = m[m.ziel.isin(auswahl_ziele)].copy()
    # μ* je Zielgröße auf das Maximum dieser Zielgröße normieren (0..1) und je Faktor das
    # MAXIMUM über die Zielgrößen nehmen: Ein Faktor zählt, wenn er für IRGENDEINE Zielgröße
    # wichtig ist. (Ein mittlerer Rang würde z. B. die Ladenkapazität verdrängen, die für die
    # Versorgung die Nummer 1 ist, für den Leuchtturm aber kaum zählt.)
    m["norm"] = m["mu_stern"] / m.groupby("ziel")["mu_stern"].transform("max")
    rang = m.groupby("faktor")["norm"].max().sort_values(ascending=False)
    namen = list(rang.index[:TOP])
    return [f for f in alle if f["name"] in namen], rang


def indizes(fA, fB, fAB):
    """S1 (Saltelli 2010) und ST (Jansen) aus den Läufen. fAB: N × k."""
    # Zentrieren: Der S1-Schätzer f(B)·(f(AB) − f(A)) ist sonst instabil, wenn das Mittel
    # groß gegenüber der Streuung ist (z. B. Versorgungsgrad ≈ 0,75 ± 0,02).
    mitte = np.mean(np.concatenate([fA, fB]))
    fA, fB, fAB = fA - mitte, fB - mitte, fAB - mitte
    var = np.var(np.concatenate([fA, fB]), ddof=1)
    s1 = np.mean(fB[:, None] * (fAB - fA[:, None]), 0) / var
    st = 0.5 * np.mean((fA[:, None] - fAB) ** 2, 0) / var
    return s1, st, var


def main():
    ap = argumente(__doc__)
    ap.add_argument("--n", type=int, default=256, help="Basispunkte N (Zweierpotenz)")
    ap.add_argument("--wiederholungen", type=int, default=None,
                    help="Seeds je Sobol-Punkt, deren Mittel zählt (Standard: V1 1, V2 3)")
    args = ap.parse_args()
    text = modus_setzen(args)
    endung = (f"_v2_{args.lage}" if args.v2 else "") + ("_rauchtest" if (args.schnell or args.gitter) else "")
    n_basis = 16 if args.schnell else args.n
    wdh = args.wiederholungen or (3 if args.v2 else 1)
    if args.v2:
        ziel_text, wert_fn = ZIEL_TEXT_V2, wert_v2
        faktoren, rang = faktoren_waehlen(endung, FAKTOREN_V2, list(ZIEL_TEXT_V2))
        grund = basis_v2(args.lage)
        basiswerte = [grund[f["schluessel"]] for f in faktoren]
    else:
        ziel_text, wert_fn = ZIEL_TEXT, wert
        faktoren, rang = faktoren_waehlen(endung)
        basiswerte = [f["basis"] for f in faktoren]
    ziele = list(ziel_text)
    k = len(faktoren)
    print("Faktoren:", [f["name"] for f in faktoren])

    sobol = qmc.Sobol(d=2 * k, scramble=True, seed=6923).random(n_basis)
    A, B = sobol[:, :k], sobol[:, k:]
    aufgaben = []
    for j in range(n_basis):
        mats = {"A": A[j], "B": B[j]}
        for i in range(k):
            ab = A[j].copy()
            ab[i] = B[j, i]
            mats[f"AB{i}"] = ab
        for name, u in mats.items():
            sz, mk = einstellungen([wert_fn(f, ui) for f, ui in zip(faktoren, u)], faktoren)
            for w in range(wdh):
                # V1 (wdh = 1): Seed 20000 + j wie bisher; V2: 20000 + 10·j + w (je Zeile gleich)
                seed = 20000 + j if wdh == 1 else 20000 + 10 * j + w
                aufgaben.append((sz, mk, seed, (name, j, w)))
    n_rausch = 4 if args.schnell else 20
    sz0, mk0 = einstellungen(basiswerte, faktoren)
    for s in range(n_rausch):
        for w in range(wdh):
            aufgaben.append((sz0, mk0, 5000 + s if wdh == 1 else 5000 + 10 * s + w, ("basis", s, w)))

    t0 = time.time()
    print(f"{len(aufgaben)} Läufe ({text}) …")
    if args.v2:
        ergebnisse = rechne_v2(aufgaben, args.lage)
    else:
        ergebnisse = [(kenn, {z: fn(df) for z, fn in ZIELE.items()}) for kenn, df, n in viele_laeufe(aufgaben)]
    print(f"fertig nach {time.time() - t0:.0f} s")

    zeilen = [{"matrix": kenn[0], "zeile": kenn[1], "wiederholung": kenn[2], **w} for kenn, w in ergebnisse]
    einzel = pd.DataFrame(zeilen)
    einzel.to_csv(VAL / f"sobol_laeufe{endung}.csv", index=False)
    # Mittel über die Wiederholungen je Punkt (bei wdh = 1 identisch mit den Einzelläufen)
    laeufe = einzel.groupby(["matrix", "zeile"], as_index=False)[ziele].mean()

    rng = np.random.default_rng(2)
    tabelle = []
    for ziel in ziele:
        def holen(mname):
            t = laeufe[laeufe.matrix == mname].sort_values("zeile")
            return t[ziel].to_numpy()
        fA, fB = holen("A"), holen("B")
        fAB = np.column_stack([holen(f"AB{i}") for i in range(k)])
        s1, st, var = indizes(fA, fB, fAB)
        h = n_basis // 2
        s1_h, st_h, _ = indizes(fA[:h], fB[:h], fAB[:h])
        boot = []
        for _ in range(500):
            idx = rng.integers(0, n_basis, n_basis)
            boot.append(np.concatenate(indizes(fA[idx], fB[idx], fAB[idx])[:2]))
        boot = np.array(boot)
        rausch_var = laeufe.loc[laeufe.matrix == "basis", ziel].var(ddof=1)
        for i, f in enumerate(faktoren):
            tabelle.append({"ziel": ziel, "faktor": f["name"], "S1": s1[i], "ST": st[i],
                            "S1_lo": np.percentile(boot[:, i], 2.5), "S1_hi": np.percentile(boot[:, i], 97.5),
                            "ST_lo": np.percentile(boot[:, k + i], 2.5), "ST_hi": np.percentile(boot[:, k + i], 97.5),
                            "S1_halbe": s1_h[i], "ST_halbe": st_h[i],
                            "varianz_gesamt": var, "anteil_rauschen": rausch_var / var if var > 0 else np.nan,
                            "N": n_basis})
    tab = pd.DataFrame(tabelle)
    tab.to_csv(VAL / f"sobol_ergebnisse{endung}.csv", index=False)
    for ziel in ziele:
        tz = tab[tab.ziel == ziel]
        print(f"\n{ziel_text[ziel]} (Rauschen {tz.anteil_rauschen.iloc[0]:.1%} der Varianz)")
        print(tz[["faktor", "S1", "S1_lo", "S1_hi", "ST", "ST_lo", "ST_hi", "ST_halbe"]].round(3).to_string(index=False))
    titel = (f"Sobol-Indizes Design S (Modell V2, Lage {args.lage}): fünf wichtigste Annahmen" if args.v2 else None)
    abbildung(tab, VAL / f"V3_sobol{endung}.png", text, ziel_text, titel)


def abbildung(tab, pfad, text, ziel_text=ZIEL_TEXT, titel=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ziele = list(ziel_text)
    fig, achsen = plt.subplots(1, len(ziele), figsize=(4.2 * len(ziele), 4.2), sharey=True)
    for ax, ziel in zip(achsen, ziele):
        tz = tab[tab.ziel == ziel]
        y = np.arange(len(tz))
        ax.barh(y + 0.2, tz.S1.clip(lower=0), 0.4, color="#4a6fa5", label="S1 (allein)")
        ax.barh(y - 0.2, tz.ST.clip(lower=0), 0.4, color="#e07b39", label="ST (mit Wechselwirkungen)")
        ax.errorbar(tz.S1.clip(lower=0), y + 0.2, xerr=[(tz.S1 - tz.S1_lo).clip(lower=0), (tz.S1_hi - tz.S1).clip(lower=0)],
                    fmt="none", ecolor="black", lw=0.7)
        ax.errorbar(tz.ST.clip(lower=0), y - 0.2, xerr=[(tz.ST - tz.ST_lo).clip(lower=0), (tz.ST_hi - tz.ST).clip(lower=0)],
                    fmt="none", ecolor="black", lw=0.7)
        ax.set_yticks(y)
        ax.set_yticklabels(tz.faktor, fontsize=8)
        ax.set_xlim(0, 1.05)
        ax.set_title(f"{ziel_text[ziel]}\nRauschen {tz.anteil_rauschen.iloc[0]:.0%} der Varianz", fontsize=9)
        ax.tick_params(axis="x", labelsize=7)
    achsen[0].legend(fontsize=7, loc="lower right")
    fig.suptitle(titel or "Sobol-Indizes der fünf wichtigsten Annahmen (Grundszenario): Anteil an der Ergebnis-Varianz", fontsize=11)
    fig.text(0.01, 0.005, fussnote(text) + " Linien: 95-%-Bootstrap.", fontsize=7)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    fig.savefig(pfad, dpi=150)
    plt.close(fig)
    print("Abbildung:", pfad)


if __name__ == "__main__":
    main()
