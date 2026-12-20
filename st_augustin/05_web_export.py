"""
ST. AUGUSTIN – SCHRITT 5: Web-Export der animierten Karte (Modell Version 2) für den One-Pager
==============================================================================================

Was macht dieses Skript?
------------------------
Es rechnet die Szenarien, die die Website zeigt, mit dem Modell Version 2 (abm.py, Design A) und
schreibt je Szenario eine kleine JSON-Datei, die der Browser abspielen kann:

  st_augustin/ergebnisse/web/<id>.json     ein Szenario (Ziel < 1,5 MB)
  st_augustin/ergebnisse/web/bewegung_<id>.json  Zählformat der Karte für die Bewegung (Ziel < 3 MB)
  st_augustin/ergebnisse/web/grundlage.json  was für alle Szenarien gleich ist (Zellen, Orte, Masten)

Welche Szenarien?
-----------------
1) Die Leiter von Design A: acht Stufen als Bitfolge über die Faktoren K W H N M A S
   (1 = Faktor auf Stufe 1, 0 = Stufe 0; F bleibt auf Stufe 0). Jede Stufe schaltet einen Stressor
   mehr dazu, von 0000000 (nur Stromausfall, Grundannahmen V2) bis 1111111 (alles zusammen).
   Die Einstellungen kommen aus abm.zelle_szenario(), also genau wie in den V2-Hauptläufen.
2) Modul B (Vorsorge) auf R0: Anteil vorsorgender Haushalte 30, 50, 80, 100 %
   (abm-Schalter modul_b_alpha; Verteilung und Arm wie im abm-Standard: "gleich", Arm 1).

Je Szenario EIN Lauf (ein Seed, 72 Stunden). Das ist ein Beispielverlauf zum Anschauen, KEINE
Schätzung: Die berichteten Zahlen (Mittel, 95-%-KI, MCSE) stehen in den Hauptläufen.

Was steht in einer Szenario-Datei? (nur Zählwerte, keine Einzelpersonen)
-----------------------------------------------------------------------
* zustand: je Stunde × bewohnte 100-m-Zelle × 5 Zustände die ANZAHL Menschen, als uint16-Feld
  (gzip + Base64, der Browser entpackt mit DecompressionStream). Die 5 Zustände fassen die
  Zustandscodes von abm.py zusammen:
      0 zuhause_versorgt  = ZUHAUSE oder VERSORGT (hat zu essen/trinken, ist daheim)
      1 mangel            = OHNE_VORRAT (daheim, aber Vorrat leer)
      2 unterwegs         = UNTERWEGS (gerade auf dem Weg / wird bedient)
      3 schlange          = SCHLANGE (wartet an einer Einrichtung)
      4 abgereist         = ABGEREIST (hat das Gebiet verlassen)
* last_e: je Stunde und Einrichtung die Last K (Kritikalität × Nachfrageanteil / Kapazitätsanteil,
  wie in 02_simulation_raeumlich.py; K > 1 = überlastet), gerundet auf 0,01.
* wartende_e: je Stunde und Einrichtung die Zahl der Wartenden (Zählwert).
* mast_an_h: je Stunde, welcher der 22 Modellmasten (je 1-km-Zelle, öffentliche Variante) Netz hat.
  KEINE EMF-Einzelstandorte: das Skript bricht ab, wenn eine andere Mastquelle aktiv ist.
* verlauf: wenige Kennlinien je Stunde (Versorgungsgrad, lange Lücke, gewarnt, Netz …).

Datenschutz: Die Agenten werden nie ausgegeben, nur Anzahlen je 100-m-Zelle (wie in der Karte).

Aufruf
------
  .venv/bin/python st_augustin/05_web_export.py --bev standard --alle-zellen   alle 192 Zellen von
                                                    Design A + 4 Vorsorge-Stufen (196 Läufe, ~17 min)
  .venv/bin/python st_augustin/05_web_export.py --bev standard|ersatz      alle 12 Szenarien
  .venv/bin/python st_augustin/05_web_export.py --bev standard --rauch     Rauchtest: 2 Szenarien,
                                                                          Ausgabe in web_rauchtest/
Laufzeit: je Szenario ein abm-Lauf mit 56.060 Agenten plus Zuordnung zu den Orten (siehe Ausgabe).
"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

ORDNER = Path(__file__).parent
PROJEKT = ORDNER.parent
sys.path.insert(0, str(PROJEKT))
sys.path.insert(0, str(PROJEKT / "bevoelkerung"))
import abm                                            # noqa: E402  (nur aufrufen, nicht ändern)
from bevoelkerung import lade_fuer_abm               # noqa: E402

# Schritt 2 wiederverwenden (lauf, baue_raum, packe …), damit Web und Karte genau gleich rechnen
_spec = importlib.util.spec_from_file_location("sim_raeumlich", ORDNER / "02_simulation_raeumlich.py")
s2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s2)
# Ortsausgänge (für die Abreise-Animation) wie in der Karte aus Schritt 3
_spec3 = importlib.util.spec_from_file_location("karte_bauen", ORDNER / "03_karte_bauen.py")
s3 = importlib.util.module_from_spec(_spec3)
_spec3.loader.exec_module(s3)

FAKTOREN_LEITER = "KWHNMAS"
LEITER = ["0000000", "1000000", "1100000", "1100100", "1110100", "1111100", "1111110", "1111111"]
VORSORGE = [0.30, 0.50, 0.80, 1.00]
SEED = 7                      # wie die Beispielläufe der Karte (02): gleicher Seed = fairer Vergleich
ZUSTAND_NAMEN = ["zuhause_versorgt", "mangel", "unterwegs", "schlange", "abgereist"]
# abm-Codes ZUHAUSE 0, SCHLANGE 1, UNTERWEGS 2, VERSORGT 3, OHNE_VORRAT 4, ABGEREIST 5 -> 5 Klassen
CODE_ZU_KLASSE = np.array([0, 3, 2, 0, 1, 4], dtype=np.int64)
VERLAUF_SPALTEN = ["versorgungsgrad", "je_luecke_lang", "gewarnt", "netz", "abgereist",
                   "schutzgrad", "kritikalitaet_anlaufstelle"]
MAX_MB = 1.5


def zellen_design_a(faktoren, basis):
    """Alle 192 Zellen von Design A (K 0/1/2 × W H N M A S je 0/1), benannt wie im Betrachter
    (z. B. K1W0H1N0M0A0S0), dazu Vorsorge 30/50/80/100 % auf "alles an" (K1, alle Bits 1).
    F bleibt auf Stufe 0 (wie im Hauptlauf)."""
    import itertools
    out = {}
    for k, *bits in itertools.product(range(3), *[(0, 1)] * 6):
        stufen = {"K": k, **dict(zip("WHNMAS", bits))}
        code = "".join(f"{f}{v}" for f, v in stufen.items())
        out[code] = (f"Zelle {code}", abm.zelle_szenario(stufen, faktoren, basis))
    alles = "K1W1H1N1M1A1S1"
    for a in VORSORGE:
        out[f"{alles}_vorsorge{int(a * 100):03d}"] = (
            f"Zelle {alles} mit {int(a * 100)} % vorsorgenden Haushalten (Modul B)",
            {**out[alles][1], "modul_b_alpha": a})
    return out


def szenarien(faktoren, basis):
    """{id: (titel, overrides)} für Leiter und Modul B."""
    out = {}
    for bits in LEITER:
        stufen = {f: int(b) for f, b in zip(FAKTOREN_LEITER, bits)}
        an = [f for f, b in stufen.items() if b] or ["keiner"]
        out[f"leiter_{bits}"] = (f"Leiter {bits} (Stressoren: {' '.join(an)})",
                                 abm.zelle_szenario(stufen, faktoren, basis))
    r0 = abm.zelle_szenario({}, faktoren, basis)
    for a in VORSORGE:
        out[f"vorsorge_{int(a * 100):03d}"] = (f"R0 mit {int(a * 100)} % vorsorgenden Haushalten (Modul B)",
                                               {**r0, "modul_b_alpha": a})
    return out


def klassen_je_zelle(zaehl_h, zellen_idx):
    """Zählwerte (Zelle, Code, Anzahl) einer Stunde -> Feld [bewohnte Zelle, 5 Klassen]."""
    feld = np.zeros((len(zellen_idx), len(ZUSTAND_NAMEN)), np.int64)
    pos = np.full(int(zellen_idx.max()) + 1, -1)
    pos[zellen_idx] = np.arange(len(zellen_idx))
    zelle, code, anzahl = (zaehl_h[:, i].astype(np.int64) for i in range(3))
    # Codes ab CODE_ORT tragen den Ort: gerade = wartet (Schlange), ungerade = wird bedient (unterwegs)
    abm_code = np.where(code >= s2.CODE_ORT, np.where((code - s2.CODE_ORT) % 2 == 1, 2, 1), code)
    np.add.at(feld, (pos[zelle], CODE_ZU_KLASSE[abm_code]), anzahl)
    return feld


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bev", choices=["standard", "ersatz"], required=True,
                    help="Startwerte der Bevölkerung (standard = Campus-File, ersatz = ohne Campus-File)")
    ap.add_argument("--rauch", action="store_true", help="Rauchtest: 2 Szenarien, eigener Ordner")
    ap.add_argument("--alle-zellen", action="store_true",
                    help="alle 192 Zellen von Design A + 4 Vorsorge-Stufen auf K1W1H1N1M1A1S1 (196 Läufe)")
    args = ap.parse_args()
    t0 = time.time()
    ziel = ORDNER / "ergebnisse" / ("web_rauchtest" if args.rauch else "web")
    ziel.mkdir(parents=True, exist_ok=True)

    faktoren, basis = abm.faktoren_laden()
    bev = dict(basis["bevoelkerung"])
    if bev.get("mast_quelle") != "emf_1km":
        raise SystemExit("Web-Export nur mit der öffentlichen Mastvariante emf_1km (keine EMF-Einzelstandorte)")
    param = json.loads((PROJEKT / "daten" / "parameter.json").read_text())
    geo = json.loads((ORDNER / "daten" / "geodaten.json").read_text())
    wege = json.loads((ORDNER / "daten" / "wege.json").read_text())
    agenten, raum_abm = lade_fuer_abm(1, k=8, seed=args.bev, **bev)
    raum = s2.baue_raum(geo, wege, agenten, param["aktionen"])
    zellen_idx = np.flatnonzero(raum["zellen_ew"] > 0)       # nur bewohnte Zellen ausgeben
    print(f"{len(agenten)} Agenten (Bevölkerung {args.bev}, V2-Schalter {bev}), "
          f"{len(zellen_idx)} bewohnte Zellen, {len(raum['service_e'])} Einrichtungen")

    # --- Grundlage: für alle Szenarien gleich ---
    mast_xy = np.round(np.asarray(raum_abm["mast_xy"], float), 1)
    assert np.all(mast_xy % 1000 == 500), "Masten nicht auf 1-km-Zellmitten: keine öffentliche Variante"
    grund = {
        "hinweis": "SIMULIERTE DATEN · Lern- und Demonstrationsmodell. Je Szenario ein Beispiellauf "
                   "(ein Seed), keine Schätzung. Anzahlen je 100-m-Zelle, keine Einzelpersonen.",
        "bevoelkerung": args.bev, "n_agenten": len(agenten), "seed": SEED, "stunden": None,
        "koordinaten": "EPSG:3035, Meter (Zellmittelpunkt)",
        "zellen_xy": [geo["zellen"][i][:2] if isinstance(geo["zellen"][i], list) else geo["zellen"][i]
                      for i in zellen_idx],
        "zellen_ew": raum["zellen_ew"][zellen_idx].tolist(),
        "einrichtungen": [{k: e.get(k) for k in ("x", "y", "service", "art", "name")}
                          for e in geo["einrichtungen"]],
        "mast_xy": mast_xy.tolist(), "mast_quelle": "emf_1km (Bundesnetzagentur, EMF-Datenbank, je 1 km gezählt)",
        "zelle_mast": None,              # wird unten gesetzt
        "zustaende": ZUSTAND_NAMEN,
        "szenarien": {},
    }
    # Mast je bewohnter Zelle (alle Menschen einer Zelle haben denselben Mast)
    zelle_mast = np.full(len(geo["zellen"]), -1)
    zelle_mast[raum["zelle"]] = raum_abm["mast"]
    grund["zelle_mast"] = zelle_mast[zellen_idx].tolist()
    # Für die Bewegungsanimation (Dateien bewegung_<id>.json, altes Zählformat der Karte):
    # Die Zellnummern in "zaehl" zählen ALLE Zellen von geodaten.json (auch unbewohnte), die
    # Einrichtungsnummer im Code (code_ort + 2·Einrichtung, +1 = wird bedient) zählt die Liste
    # "einrichtungen" oben (gleiche Reihenfolge wie geodaten.json).
    assert len(raum["service_e"]) == len(geo["einrichtungen"])
    grund["bewegung"] = {
        "code_ort": s2.CODE_ORT,
        "codes": "0 zuhause, 1 Schlange, 2 unterwegs, 3 versorgt, 4 ohne Vorrat, 5 abgereist; "
                 "ab code_ort: code_ort + 2·Einrichtung (+1 = wird gerade bedient)",
        "zellen_alle_xy": [z[:2] for z in geo["zellen"]],
        "zellen_alle_ew": raum["zellen_ew"].tolist(),
        "ausgaenge": s3.ortsausgaenge(geo),
    }

    if args.alle_zellen:
        alle = zellen_design_a(faktoren, basis)
        if args.rauch:
            alle = {k: alle[k] for k in ("K0W0H0N0M0A0S0", "K1W1H1N1M1A1S1_vorsorge100")}
    else:
        alle = szenarien(faktoren, basis)
        if args.rauch:
            alle = {k: alle[k] for k in ("leiter_0000000", "vorsorge_100")}
    for sid, (titel, sz) in alle.items():
        t1 = time.time()
        erg = s2.lauf(param, agenten, raum_abm, raum, sz, seed=SEED, aufzeichnen=True)
        H = len(erg["verlauf"])
        feld = np.stack([klassen_je_zelle(z, zellen_idx) for z in erg["zaehl"]])     # [H, Z, 5]
        assert (feld.sum((1, 2)) == len(agenten)).all(), "Zählwerte ergeben nicht die Einwohnerzahl"
        assert feld.max() < 65536
        v = erg["verlauf"]
        out = {
            "id": sid, "titel": titel, "hinweis": grund["hinweis"], "stunden": H,
            "form": [H, len(zellen_idx), len(ZUSTAND_NAMEN)],
            "zustand": s2.packe(feld, np.uint16),
            "last_e": np.round(erg["last_e"], 2).tolist(),
            "wartende_e": erg["nf_e"].tolist(),
            "mast_an_h": erg["mast_h"],
            "verlauf": {c: [None if x != x else round(float(x), 4) for x in v[c]]
                        for c in VERLAUF_SPALTEN if c in v.columns},
            "einstellungen": {k: w for k, w in sz.items() if isinstance(w, (int, float, str, bool, type(None)))},
        }
        # Bewegung: Zählwerte (Zelle, Code, Anzahl) je Stunde wie in der Karte (02/03)
        bew = {"id": sid, "titel": titel, "hinweis": grund["hinweis"], "stunden": H,
               "zaehl": s2.packe(np.concatenate(erg["zaehl"]), np.uint16),
               "zaehl_laengen": [len(x) for x in erg["zaehl"]]}
        pfad_b = ziel / f"bewegung_{sid}.json"
        pfad_b.write_text(json.dumps(bew, ensure_ascii=False, separators=(",", ":")))
        pfad = ziel / f"{sid}.json"
        pfad.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
        mb = pfad.stat().st_size / 1e6
        grund["szenarien"][sid] = titel
        grund["stunden"] = H
        print(f"  {sid}: {mb:.2f} MB, {time.time() - t1:.0f} s, Versorgungsgrad Ø "
              f"{v.versorgungsgrad.mean():.2f}, abgereist Ende {feld[-1, :, 4].sum() / len(agenten):.0%}"
              + ("   ZU GROSS" if mb > MAX_MB else "")
              + f"; Bewegung {pfad_b.stat().st_size / 1e6:.2f} MB")
    (ziel / "grundlage.json").write_text(json.dumps(grund, ensure_ascii=False, separators=(",", ":")))
    print(f"grundlage.json: {(ziel / 'grundlage.json').stat().st_size / 1e6:.2f} MB; gesamt {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
