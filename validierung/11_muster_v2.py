"""Muster-Validierung (POM) auf Modell Version 2 – Präregistrierung V2 Teil 1, Abschnitt 9 (Frage C).

ALLE Modellwerte sind SIMULIERT.
- Ziele, Toleranzen und Ampelregeln unverändert aus validierung/muster.json (SHA-Prüfung wie in 01).
- Jede Variante aus muster.json rechnet auf der V2-Basis in R0 (Design A: S = 1, sonst Stufe 0);
  die Variante überschreibt nur ihre eigenen Schlüssel (Dauer, Uhrzeit, Warnung, Temperatur, …).
- M1/M1b gelten als Kalibriermuster (Abweichung 9), zählen nicht als Validierung.
- Neues Muster M11 (Abweichung 10): Geräte-Notfälle (O2/Beatmung) in R0, 72 h; Ziel 15,
  grün 8–30, gelb 4–8 oder 30–45, Quelle zu prüfen → höchstens gelb. Modellwert war vorab bekannt.
- 20 Läufe je Variante (muster.json), Seeds 0–19, gepaart über Varianten.
Aufruf: .venv/bin/python validierung/11_muster_v2.py [--schnell]
"""
import argparse
import importlib.util
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

VAL = Path(__file__).resolve().parent
sys.path.insert(0, str(VAL))
spec01 = importlib.util.spec_from_file_location("muster01", VAL / "01_muster_pruefen.py")
m01 = importlib.util.module_from_spec(spec01)
spec01.loader.exec_module(m01)          # bringt gemeinsam/abm mit (abm.py unverändert)
import gemeinsam  # noqa: E402
abm = gemeinsam.abm
import json  # noqa: E402

M11 = {"id": "M11", "name": "Geräte-Notfälle (O2/Beatmung) Berlin Südwest Jan. 2026, auf Sankt Augustin 72 h",
       "rolle": "Validierung (Präreg V2, Abschnitt 9; Modellwert vorab bekannt, kein blinder Test)",
       "variante": "R0", "groesse": "geraet_notfaelle", "zielwert": 15, "gruen": [8, 30], "gelb": [4, 45],
       "quelle": "Feuerwehrprotokoll Berlin nach Podcast (Sekundärquelle, zu prüfen)", "quelle_geprueft": False}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--schnell", action="store_true", help="Rauchtest: 2 Läufe je Variante")
    args = ap.parse_args()
    m01.praeregistrierung_pruefen()
    spec = json.loads((VAL / "muster.json").read_text(encoding="utf-8"))
    n_laeufe = 2 if args.schnell else spec["laeufe_je_variante"]
    faktoren, basis = abm.faktoren_laden()
    abm.bevoelkerung_aktivieren(True, **basis.get("bevoelkerung", {}))
    from faktoren import LAGEN_V2
    grund = abm.zelle_szenario(LAGEN_V2["R0"], faktoren, basis)
    varianten = {**{k: v["abm"] for k, v in spec["varianten"].items()}, "R0": {}}
    plan = []
    for name, ueber in varianten.items():
        for s in range(n_laeufe):
            plan.append({"seed": s, "szenario": {**grund, **ueber}, "variante": name, "verlauf": True})
    t0 = time.time()
    print(f"Muster V2: {len(varianten)} Varianten × {n_laeufe} Läufe = {len(plan)}", flush=True)
    kz, _, verl = abm.plan_rechnen(gemeinsam.PARAM, gemeinsam.PERSONEN, plan)
    n = gemeinsam.EINWOHNER_STADT
    zeilen = []
    for i, a in enumerate(plan):
        k = m01.kennzahlen(verl[i], n, {**grund, **varianten[a["variante"]]})
        k["geraet_notfaelle"] = float(kz.loc[i, "geraet_notfaelle"]) if "geraet_notfaelle" in kz.columns else np.nan
        zeilen.append({"variante": a["variante"], "seed": a["seed"], **k})
    laeufe = pd.DataFrame(zeilen)
    endung = "_rauchtest" if args.schnell else ""
    laeufe.to_csv(VAL / f"muster_v2_laeufe{endung}.csv", index=False)

    v1 = pd.read_csv(VAL / "muster_ergebnisse.csv").set_index("id")
    tab = []
    for m in spec["muster"] + [M11]:
        x = laeufe.loc[laeufe["variante"] == m["variante"], m["groesse"]].dropna().to_numpy()
        mittel = float(x.mean()) if len(x) else np.nan
        se = float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else 0.0
        farbe, zusatz = m01.ampel(m, mittel, se)
        rolle = "Kalibrierung (zählt nicht als Validierung, Abw. 9)" if m["id"] in ("M1", "M1b") else m["rolle"]
        tab.append({"id": m["id"], "muster": m["name"], "rolle": rolle, "variante": m["variante"],
                    "groesse": m["groesse"], "ziel": m["zielwert"], "gruen_von": m["gruen"][0],
                    "gruen_bis": m["gruen"][1], "gelb_von": m["gelb"][0], "gelb_bis": m["gelb"][1],
                    "modell_v2_mittel": mittel, "modell_v2_se": se,
                    "modell_v2_p05": float(np.percentile(x, 5)) if len(x) else np.nan,
                    "modell_v2_p95": float(np.percentile(x, 95)) if len(x) else np.nan,
                    "laeufe": len(x), "ampel_v2": farbe, "hinweis_v2": zusatz,
                    "modell_v1_mittel": v1["modell_mittel"].get(m["id"], np.nan),
                    "ampel_v1": v1["ampel"].get(m["id"], "–"), "quelle": m["quelle"]})
    tab = pd.DataFrame(tab)
    tab.to_csv(VAL / f"muster_v2_ergebnisse{endung}.csv", index=False)
    with pd.option_context("display.width", 220, "display.max_colwidth", 30):
        print(tab[["id", "groesse", "ziel", "modell_v1_mittel", "ampel_v1", "modell_v2_mittel",
                   "modell_v2_se", "ampel_v2", "hinweis_v2"]].to_string(index=False))
    print(f"Laufzeit {time.time() - t0:.0f} s. SIMULIERT.")


if __name__ == "__main__":
    main()
