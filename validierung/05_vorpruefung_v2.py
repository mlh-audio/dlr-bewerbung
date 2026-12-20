"""Vorprüfung von Design A (Präregistrierung V2, Abschnitt 4; OSF https://osf.io/kb58w/).

ALLE DATEN SIND SIMULIERT (synthetische Bevölkerung, Modell Version 2).

Was das Skript tut (präregistriert, Abschnitte 4, 6.4 und 7.2):
  * 19 Zellen × 30 Läufe = 570 Läufe, Seeds 9000–9029 (im Hauptlauf nicht wiederverwendet):
      R0; jeder zweistufige Faktor einzeln an (W, H, F, N, M, A); K auf Stufe 1 und 2;
      „alle an“ (alle sieben Faktoren auf 1, K = 1); jeder Faktor einzeln aus „alle an“ aus (7);
      alle 17 mit S = an. Dazu R0 und „alle an“ mit S = aus (2 Zellen).
  * Streichregel: Ein Faktor wird gestrichen, wenn das 95-%-Intervall seines gepaarten Effekts
    in BEIDEN Lagen (aus R0 / aus „alle an“), im Stadtmittel UND in G1 und für Y1, Y2, Y5c ganz
    innerhalb ±δ_v liegt (1 pp, 0,5 h, 10 je 1.000). K und S werden nie gestrichen.
  * δ-Regel: δ_Y1 = max(2 pp; 10 % von Y1_G1 in „alle an“), δ_Y2 = max(2 h; 10 % von Y2_G1).
  * Laufzahl: n_H = kleinstes Vielfaches von 10 in [30, 200] mit 2,50·σ_Δ/√n ≤ δ/2.

VERBLINDUNG (Abschnitt 4 „Was die Vorprüfung nicht ansieht“):
  * Ausgegeben werden nur Einzeleffekte (gepaarte Differenzen), Streuungen und Grundniveaus.
  * Δ = IC_G1 − IC_Mitte wird nur intern je Seed gebildet; ausgegeben wird NUR seine
    Standardabweichung (σ_Δ), nie Mittel oder Intervall.
  * Grundniveaus: nur „alle an“ (für δ) und das Stadtmittel in R0. Das G1-Niveau in R0 wird
    nicht ausgegeben, damit sich IC_G1 aus den Ausgaben nicht zusammensetzen lässt.
  * Die Rohläufe werden gzip-komprimiert abgelegt, ihr SHA-256 in vorpruefung_v2_versiegelt.sha256.
    Sie werden erst nach dem Hauptlauf geöffnet (nur für den Platzhalter-Test).

Aufruf:  .venv/bin/python validierung/05_vorpruefung_v2.py [--schnell] [--prozesse 8]
Ausgaben (validierung/):
  vorpruefung_v2_effekte.csv     Effekt je Faktor × Lage × Gruppe (stadt, G1) × Maß, 95-%-KI, MCSE
  vorpruefung_v2_streichung.csv  Entscheidung je Faktor
  vorpruefung_v2_kennwerte.json  Grundniveaus, δ, σ_Δ (verblindet), n_H, Laufzeit
  vorpruefung_v2_laeufe.csv.gz   Rohläufe (VERSIEGELT, nicht öffnen)
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent.parent
VAL = ORDNER / "validierung"
sys.path.insert(0, str(ORDNER))
import abm  # noqa: E402

FAKTOREN = ["K", "W", "H", "F", "N", "M", "A"]          # die sieben Stressoren; S ist Strukturschalter
GRENZE = {"Y1": 1.0, "Y2": 0.5, "Y5c": 10.0}          # Äquivalenzgrenzen δ_v (Abschnitt 4)
MASSE = list(GRENZE)
GRUPPEN = ["stadt", "G1"]
B = 10_000                                             # Bootstrap-Ziehungen


def zellen():
    """Die 19 Zellen der Vorprüfung als {Name: Stufen}."""
    alle = {f: 1 for f in FAKTOREN}
    z = {"R0": {"S": 1}}
    for f in FAKTOREN:
        z[f"{f}1"] = {f: 1, "S": 1}
    z["K2"] = {"K": 2, "S": 1}
    z["alle_an"] = {**alle, "S": 1}
    for f in FAKTOREN:
        z[f"alle_an_ohne_{f}"] = {**alle, f: 0, "S": 1}
    z["R0_S0"] = {"S": 0}
    z["alle_an_S0"] = {**alle, "S": 0}
    return z


def bootstrap_ki(d, rng, stufe=0.95):
    """Perzentil-Intervall des Mittels (gepaarte Differenzen je Seed) und Normal-Intervall aus dem MCSE."""
    d = np.asarray(d, float)
    n = len(d)
    mittel = rng.choice(d, (B, n)).mean(1)
    a = (1 - stufe) / 2
    lo, hi = np.quantile(mittel, [a, 1 - a])
    mcse = d.std(ddof=1) / np.sqrt(n)
    z = 1.959964
    breite_b, breite_n = hi - lo, 2 * z * mcse
    # Präregistriert (7.1): weichen beide um > 10 % der Breite ab, das breitere berichten
    if breite_n > 0 and abs(breite_b - breite_n) > 0.1 * max(breite_b, breite_n) and breite_n > breite_b:
        lo, hi = d.mean() - z * mcse, d.mean() + z * mcse
    return float(d.mean()), float(lo), float(hi), float(mcse)


def main():
    ap = argparse.ArgumentParser(description="Vorprüfung Design A (Präregistrierung V2)")
    ap.add_argument("--schnell", action="store_true", help="Rauchtest: 3 Seeds, Ausgaben mit _rauchtest")
    ap.add_argument("--prozesse", type=int, default=None)
    args = ap.parse_args()
    if args.prozesse:
        abm.BEVOELKERUNG["prozesse"] = args.prozesse
    endung = "_rauchtest" if args.schnell else ""
    seeds = list(range(9000, 9003 if args.schnell else 9030))

    t0 = time.time()
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(**basis["bevoelkerung"])
    param, personen = abm.lade()
    if abm.bevoelkerung_laden(1) is None:
        sys.exit("Keine synthetische Bevölkerung – die Vorprüfung braucht sie.")

    aufgaben = []
    for name, stufen in zellen().items():
        sz = abm.zelle_szenario(stufen, faktoren, basis)
        for s in seeds:
            aufgaben.append({"seed": s, "szenario": sz, "zelle": name})
    print(f"Vorprüfung: {len(zellen())} Zellen × {len(seeds)} Seeds = {len(aufgaben)} Läufe", flush=True)
    _, gr, _ = abm.plan_rechnen(param, personen, aufgaben)
    laufzeit = time.time() - t0

    # Rohläufe versiegeln (nicht ansehen)
    roh = VAL / f"vorpruefung_v2_laeufe{endung}.csv.gz"
    gr.to_csv(roh, index=False, compression={"method": "gzip", "mtime": 0})
    sha = hashlib.sha256(roh.read_bytes()).hexdigest()
    (VAL / f"vorpruefung_v2_versiegelt{endung}.sha256").write_text(
        f"{sha}  validierung/{roh.name}\n# Rohläufe der Vorprüfung; erst nach dem Hauptlauf öffnen "
        f"(nur Platzhalter-Test, Präregistrierung V2 Abschnitt 4).\n", encoding="utf-8")

    alle = gr[gr.teil == "alle"]
    alle = alle.assign(Y1=alle["Y1"] * 100.0)          # Y1 in Prozentpunkten (Modell: Anteil 0–1)
    tab = {m: alle.pivot_table(index="seed", columns=["zelle", "gruppe"], values=m) for m in MASSE}
    rng = np.random.default_rng(20261220)

    # --- Einzeleffekte in beiden Lagen --------------------------------------------------------
    zeilen = []
    for f in FAKTOREN:
        paare = [("aus_R0", f"{f}1", "R0")]
        if f == "K":
            paare.append(("aus_R0_Stufe2", "K2", "R0"))
        paare.append(("aus_alle_an", "alle_an", f"alle_an_ohne_{f}"))
        for lage, mit, ohne in paare:
            for g in GRUPPEN:
                for m in MASSE:
                    d = tab[m][(mit, g)] - tab[m][(ohne, g)]
                    mw, lo, hi, mcse = bootstrap_ki(d.values, rng)
                    innen = (lo > -GRENZE[m]) and (hi < GRENZE[m])
                    zeilen.append({"faktor": f, "lage": lage, "gruppe": g, "mass": m, "effekt": mw,
                                   "ki95_unten": lo, "ki95_oben": hi, "mcse": mcse, "grenze": GRENZE[m],
                                   "innerhalb_grenze": innen})
    # S: Effekt beschreibend (wird nie gestrichen)
    for lage, mit, ohne in [("aus_R0", "R0", "R0_S0"), ("aus_alle_an", "alle_an", "alle_an_S0")]:
        for g in GRUPPEN:
            for m in MASSE:
                mw, lo, hi, mcse = bootstrap_ki((tab[m][(mit, g)] - tab[m][(ohne, g)]).values, rng)
                zeilen.append({"faktor": "S", "lage": lage, "gruppe": g, "mass": m, "effekt": mw,
                               "ki95_unten": lo, "ki95_oben": hi, "mcse": mcse, "grenze": GRENZE[m],
                               "innerhalb_grenze": (lo > -GRENZE[m]) and (hi < GRENZE[m])})
    eff = pd.DataFrame(zeilen)
    eff.to_csv(VAL / f"vorpruefung_v2_effekte{endung}.csv", index=False, float_format="%.4f")

    # --- Streichregel ---------------------------------------------------------------------------
    entscheid = []
    for f in FAKTOREN + ["S"]:
        e = eff[eff.faktor == f]
        alle_innen = bool(e.innerhalb_grenze.all())
        if f in ("K", "S"):
            urteil = "bleibt (nie gestrichen)"
        else:
            urteil = "gestrichen" if alle_innen else "bleibt"
        entscheid.append({"faktor": f, "alle_intervalle_innerhalb": alle_innen,
                          "anzahl_intervalle": len(e), "davon_innerhalb": int(e.innerhalb_grenze.sum()),
                          "urteil": urteil})
    st = pd.DataFrame(entscheid)
    st.to_csv(VAL / f"vorpruefung_v2_streichung{endung}.csv", index=False)
    bleiben = [r["faktor"] for r in entscheid if r["faktor"] in FAKTOREN and r["urteil"] != "gestrichen"]

    # --- Grundniveaus und δ ----------------------------------------------------------------------
    niveau = {m: {"alle_an_G1": float(tab[m][("alle_an", "G1")].mean()),
                  "alle_an_stadt": float(tab[m][("alle_an", "stadt")].mean()),
                  "R0_stadt": float(tab[m][("R0", "stadt")].mean())} for m in MASSE}
    delta = {"Y1": max(2.0, 0.1 * niveau["Y1"]["alle_an_G1"]), "Y2": max(2.0, 0.1 * niveau["Y2"]["alle_an_G1"])}
    # Hinweis: Gilt „alle an“ nach Streichung mit weniger Faktoren, wird das Niveau in Teil 2 aus der
    # Zelle mit den verbleibenden Faktoren genommen; mit allen sieben Faktoren ist es diese Zelle.

    # --- σ_Δ verblindet ----------------------------------------------------------------------------
    # IC_g = [Y_g(alle an) − Y_g(R0)] − Σ_f [Y_g(f1) − Y_g(R0)] über die verbleibenden Faktoren.
    # „alle an“ nach Streichung = Zelle, in der genau die verbleibenden Faktoren an sind. Diese Zelle
    # gibt es in der Vorprüfung nur, wenn höchstens ein Faktor gestrichen wird (alle_an_ohne_f).
    gestrichen = [f for f in FAKTOREN if f not in bleiben]
    if not gestrichen:
        zelle_alle = "alle_an"
    elif len(gestrichen) == 1:
        zelle_alle = f"alle_an_ohne_{gestrichen[0]}"
    else:
        zelle_alle = "alle_an"     # Näherung, in Teil 2 als solche benannt
    sigma, n_h = {}, {}
    for m in ("Y1", "Y2"):
        def ic(g):
            t = tab[m]
            return (t[(zelle_alle, g)] - t[("R0", g)]) - sum(t[(f"{f}1", g)] - t[("R0", g)] for f in bleiben)
        d = (ic("G1") - ic("mitte")).values      # NUR intern
        s = float(np.std(d, ddof=1))
        sigma[m] = s
        n = next((k for k in range(30, 201, 10) if 2.50 * s / np.sqrt(k) <= delta[m] / 2), None)
        n_h[m] = n if n is not None else 200
        sigma[m + "_reicht_200"] = n is not None
        del d
    kenn = {
        "hinweis": "SIMULIERT. Vorprüfung Design A, Präregistrierung V2 (OSF kb58w). Δ nur als SD (verblindet).",
        "seeds": [seeds[0], seeds[-1]], "zellen": len(zellen()), "laeufe": len(aufgaben),
        "laufzeit_s": round(laufzeit, 1),
        "grundniveaus": niveau, "delta": delta,
        "faktoren_bleiben": bleiben, "faktoren_gestrichen": gestrichen, "zelle_alle_an_fuer_sigma": zelle_alle,
        "sigma_delta_verblindet": sigma, "n_H_je_mass": n_h, "n_H": max(n_h.values()),
        "rohlaeufe_sha256": sha,
    }
    (VAL / f"vorpruefung_v2_kennwerte{endung}.json").write_text(
        json.dumps(kenn, indent=2, ensure_ascii=False), encoding="utf-8")

    print(st.to_string(index=False))
    print(json.dumps({k: kenn[k] for k in ("delta", "faktoren_gestrichen", "sigma_delta_verblindet", "n_H",
                                            "laufzeit_s")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
