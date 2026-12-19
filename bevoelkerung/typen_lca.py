"""
Soziodemografische Typen per latenter Klassenanalyse (LCA) – Paket 2b, Plan 1.2 Punkt 5
=====================================================================================

ALLE PERSONEN SIND SIMULIERT.  Die LCA fasst die synthetische Bevölkerung in wenige, verständliche
Typen zusammen (z. B. „Hochaltrige mit Pflegebedarf“).  Ehrlicher Hinweis (v2_umsetzung_recherche.md
2.1): Das ist vor allem DATENREDUKTION für Auswertung und Karte.  Das ABM nutzt die Merkmale
ohnehin direkt; ein neuer Verhaltensmechanismus entsteht durch die Typen nicht.

Was ist eine LCA?
-----------------
Man nimmt an, dass es K unbeobachtete Klassen gibt.  Innerhalb einer Klasse sind die Indikatoren
unabhängig („lokale Unabhängigkeit“); jede Klasse hat ihr eigenes Antwortprofil θ (z. B. „in
Klasse 3 haben 90 % kein Auto“).  Geschätzt wird mit dem EM-Algorithmus:
  E-Schritt: für jede Person die Wahrscheinlichkeit, zu jeder Klasse zu gehören (Posterior),
             aus den aktuellen Klassenanteilen π und Profilen θ (Satz von Bayes)
  M-Schritt: π und θ als posterior-gewichtete Anteile neu berechnen
Das wiederholt man, bis sich die Log-Likelihood kaum noch ändert.  Weil EM in lokalen Maxima
landen kann, gibt es mehrere Starts; der beste zählt.
Eigene Umsetzung in numpy (StepMix ist nicht installiert; die Formeln sind die Standard-LCA).

Wahl der Klassenzahl K (vorab festgelegt)
-----------------------------------------
Gerechnet wird K = 1 … 8 auf Replikat 1.  Gewählt wird das K mit dem kleinsten BIC unter den
Lösungen mit (a) kleinster Klasse ≥ 3 % und (b) relativer Entropie ≥ 0,70 (Trennschärfe).
Bei 56.060 Personen sinkt der BIC oft bis zum größten K; die Nebenbedingungen und die
Deutbarkeit entscheiden dann mit (Nylund et al. 2007; Nylund-Gibson & Choi 2018 – zu prüfen).
Die übrigen Replikate werden mit den Parametern von Replikat 1 klassifiziert (größte
Posterior-Wahrscheinlichkeit).  So bedeutet „Typ 3“ in allen Replikaten dasselbe.

Indikatoren (kategorial, je Person): Altersgruppe (7), Haushaltstyp (hh_typ 0–5), Kind unter 6
im Haushalt, Auto, mobil eingeschränkt, Medikamente, Pflegebedarf, Heizung ohne Strom,
Stockwerk ≥ 3.  Bildung fehlt im Seed (Plan 5.3).

Ausgabe
  agenten/typen/{,ersatz_}typen_rNN.npy   Typ je Person (lokal, gitignored)
  daten/typen_lca_auswahl.csv             Kennzahlen je K (öffentlich)
  daten/typen_lca_profile.csv             Klassenanteile und Antwortprofile (öffentlich, aggregiert)
  daten/typen_lca_anteile.csv             Klassenanteile je Replikat und Gruppe G1–G4 (öffentlich)

Aufruf:  .venv/bin/python bevoelkerung/typen_lca.py [--seed standard|ersatz|beide]
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
if str(ORDNER) not in sys.path:
    sys.path.insert(0, str(ORDNER))
TYPEN_ORDNER = ORDNER / "agenten" / "typen"
DATEN = ORDNER / "daten"
K_BEREICH = range(1, 9)
MIN_KLASSE, MIN_ENTROPIE, STARTS = 0.03, 0.70, 6

ALTER_KLASSEN = ["0–17", "18–29", "30–49", "50–64", "65–74", "75–84", "85+"]
HH_TYP = ["GU", "allein", "Paar ohne Kind", "Paar mit Kind", "alleinerziehend", "sonstiger Mehrpers."]


def indikatoren(pers):
    """Matrix N × J (ganzzahlige Kategorien) und Namen/Kategorien je Indikator."""
    kind6 = pers.alter.lt(6).groupby(pers.haushalt_id).transform("any").astype(int)
    agr = np.searchsorted([18, 30, 50, 65, 75, 85], pers.alter.to_numpy(), side="right")
    spalten = {
        "altersgruppe": (agr, ALTER_KLASSEN),
        "haushaltstyp": (pers.hh_typ.to_numpy(), HH_TYP),
        "kind_unter_6": (kind6.to_numpy(), ["nein", "ja"]),
        "auto": (pers.auto.to_numpy(), ["nein", "ja"]),
        "mobil_eingeschraenkt": (pers.mobil_eingeschraenkt.to_numpy(), ["nein", "ja"]),
        "medikamente": (pers.medikamente.to_numpy(), ["nein", "ja"]),
        "pflegebedarf": (pers.pflegebedarf.to_numpy(), ["nein", "ja"]),
        "heizung_ohne_strom": (pers.heizung_ohne_strom.to_numpy(), ["nein", "ja"]),
        "stockwerk_ab_3": ((pers.stockwerk.to_numpy() >= 3).astype(int), ["nein", "ja"]),
    }
    x = np.column_stack([v for v, _ in spalten.values()]).astype(int)
    return x, {k: kat for k, (_, kat) in spalten.items()}


def _einshot(x, kategorien):
    """One-Hot-Kodierung N × ΣC und die Blockgrenzen je Indikator."""
    groessen = [len(k) for k in kategorien.values()]
    grenzen = np.concatenate([[0], np.cumsum(groessen)])
    oh = np.zeros((len(x), grenzen[-1]))
    for j in range(x.shape[1]):
        oh[np.arange(len(x)), grenzen[j] + x[:, j]] = 1
    return oh, grenzen


def _normieren(theta, grenzen):
    for j in range(len(grenzen) - 1):
        blk = theta[:, grenzen[j]:grenzen[j + 1]]
        theta[:, grenzen[j]:grenzen[j + 1]] = blk / blk.sum(1, keepdims=True)
    return theta


def _posterior(oh, pi, theta):
    log = oh @ np.log(theta).T + np.log(pi)                # N × K: log P(x, Klasse)
    m = log.max(1, keepdims=True)
    p = np.exp(log - m)
    s = p.sum(1, keepdims=True)
    return p / s, float((np.log(s) + m).sum())


def em(oh, grenzen, k, rng, max_iter=1000, toleranz=1e-7):
    """Ein EM-Lauf; Start: zufällige Posterior-Zuteilung (Dirichlet)."""
    r = rng.dirichlet(np.ones(k), size=len(oh))
    ll_alt = -np.inf
    for it in range(max_iter):
        pi = r.mean(0)
        theta = _normieren(r.T @ oh + 1e-6, grenzen)          # kleiner Zuschlag: kein log(0)
        r, ll = _posterior(oh, pi, theta)
        if abs(ll - ll_alt) < toleranz * abs(ll):
            break
        ll_alt = ll
    return pi, theta, ll, r, it + 1


def anpassen(oh, grenzen, k, seed):
    rng = np.random.default_rng([20261219, k, seed])
    beste = None
    for _ in range(STARTS if k > 1 else 1):
        erg = em(oh, grenzen, k, rng)
        if beste is None or erg[2] > beste[2]:
            beste = erg
    pi, theta, ll, r, it = beste
    # Klassen nach Größe sortieren (Typ 0 = größte), damit die Nummern stabil lesbar sind
    reihe = np.argsort(-pi)
    pi, theta, r = pi[reihe], theta[reihe], r[:, reihe]
    n = len(oh)
    npar = (k - 1) + k * int(sum(grenzen[j + 1] - grenzen[j] - 1 for j in range(len(grenzen) - 1)))
    entropie = 1.0 if k == 1 else 1 - float(-(r * np.log(np.clip(r, 1e-300, 1))).sum()) / (n * np.log(k))
    return {"k": k, "loglik": ll, "parameter": npar, "bic": -2 * ll + npar * np.log(n),
            "aic": -2 * ll + 2 * npar, "entropie": entropie, "kleinste_klasse": float(pi.min()),
            "iterationen": it, "pi": pi, "theta": theta}


def profil_tabelle(fit, kategorien, grenzen, seed):
    zeilen = []
    for c in range(fit["k"]):
        for j, (name, kat) in enumerate(kategorien.items()):
            for i, kname in enumerate(kat):
                zeilen.append({"seed": seed, "typ": c, "anteil_typ": round(float(fit["pi"][c]), 4),
                               "indikator": name, "kategorie": kname,
                               "wahrscheinlichkeit": round(float(fit["theta"][c, grenzen[j] + i]), 4)})
    return pd.DataFrame(zeilen)


def kurzname(fit, kategorien, grenzen, pop_theta):
    """Automatische Kurzbeschreibung je Typ: die 3 Kategorien mit dem größten Abstand zur
    Gesamtbevölkerung (nur zum Lesen; keine inhaltliche Festlegung)."""
    namen = []
    flach = [(n, k) for n, kat in kategorien.items() for k in kat]
    for c in range(fit["k"]):
        diff = fit["theta"][c] - pop_theta
        top = np.argsort(-diff)[:3]
        namen.append("; ".join(f"{flach[t][0]}={flach[t][1]} ({fit['theta'][c, t]:.0%})" for t in top))
    return namen


def lade_typen(replikat=1, seed="standard"):
    vor = "" if seed == "standard" else "ersatz_"
    pfad = TYPEN_ORDNER / f"{vor}typen_r{int(replikat):02d}.npy"
    if not pfad.exists():
        raise FileNotFoundError(f"{pfad} fehlt – erst bevoelkerung/typen_lca.py laufen lassen.")
    return np.load(pfad)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", choices=["standard", "ersatz", "beide"], default="beide")
    ap.add_argument("--replikate", type=int, default=20)
    a = ap.parse_args()
    from bevoelkerung import lade_bevoelkerung, gruppen
    seeds = ["standard", "ersatz"] if a.seed == "beide" else [a.seed]
    auswahl, profile, anteile = [], [], []
    TYPEN_ORDNER.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        t0 = time.time()
        pers = lade_bevoelkerung(1, seed, merkmale="v2")
        x, kategorien = indikatoren(pers)
        oh, grenzen = _einshot(x, kategorien)
        fits = {}
        for k in K_BEREICH:
            fits[k] = anpassen(oh, grenzen, k, 1 if seed == "standard" else 2)
            f = fits[k]
            auswahl.append({"seed": seed, **{c: f[c] for c in ["k", "loglik", "parameter", "bic", "aic", "entropie",
                                                               "kleinste_klasse", "iterationen"]}})
            print(f"  {seed} K={k}: BIC {f['bic']:.0f}, Entropie {f['entropie']:.3f}, "
                  f"kleinste Klasse {f['kleinste_klasse']:.1%}", flush=True)
        zulaessig = [k for k in K_BEREICH if k > 1 and fits[k]["kleinste_klasse"] >= MIN_KLASSE
                     and fits[k]["entropie"] >= MIN_ENTROPIE]
        k_wahl = min(zulaessig, key=lambda k: fits[k]["bic"]) if zulaessig else 1
        fit = fits[k_wahl]
        for z in auswahl:
            if z["seed"] == seed:
                z["gewaehlt"] = z["k"] == k_wahl
        pop = oh.mean(0)
        namen = kurzname(fit, kategorien, grenzen, pop)
        prof = profil_tabelle(fit, kategorien, grenzen, seed)
        prof["kurzbeschreibung"] = prof.typ.map(dict(enumerate(namen)))
        profile.append(prof)
        print(f"  {seed}: gewählt K = {k_wahl}")
        for c, nm in enumerate(namen):
            print(f"    Typ {c} ({fit['pi'][c]:.1%}): {nm}")
        # alle Replikate mit den Parametern von Replikat 1 klassifizieren
        for r in range(1, a.replikate + 1):
            p = pers if r == 1 else lade_bevoelkerung(r, seed, merkmale="v2")
            xo, _ = indikatoren(p)
            oh_r, _ = _einshot(xo, kategorien)
            post, _ = _posterior(oh_r, fit["pi"], fit["theta"])
            typ = post.argmax(1).astype(np.int8)
            vor = "" if seed == "standard" else "ersatz_"
            np.save(TYPEN_ORDNER / f"{vor}typen_r{r:02d}.npy", typ)
            g = gruppen(p)
            for gname, m in [("stadt", np.ones(len(p), bool))] + [(c.upper() if c != "mitte" else "Mitte",
                                                                      g[c].to_numpy() == 1)
                                                                     for c in ["g1", "g2", "g3", "g4", "mitte"]]:
                h = np.bincount(typ[m], minlength=k_wahl) / max(m.sum(), 1)
                anteile.append({"seed": seed, "replikat": r, "gruppe": gname,
                                **{f"typ_{c}": round(float(v), 4) for c, v in enumerate(h)}})
        print(f"  {seed}: {a.replikate} Replikate klassifiziert ({time.time() - t0:.0f} s)")
    pd.DataFrame(auswahl).round(4).to_csv(DATEN / "typen_lca_auswahl.csv", index=False)
    pd.concat(profile).to_csv(DATEN / "typen_lca_profile.csv", index=False)
    pd.DataFrame(anteile).to_csv(DATEN / "typen_lca_anteile.csv", index=False)
    (DATEN / "typen_lca_regel.json").write_text(json.dumps(
        {"k_bereich": list(K_BEREICH), "min_klasse": MIN_KLASSE, "min_entropie": MIN_ENTROPIE, "starts": STARTS,
         "regel": "kleinster BIC unter den K mit kleinster Klasse >= min_klasse und Entropie >= min_entropie; "
                  "Replikate 2-20 mit den Parametern von Replikat 1 klassifiziert"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
