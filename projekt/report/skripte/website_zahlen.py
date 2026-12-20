"""Kennzahlen der Projektseite (Version 2) aus den Ergebnisdateien sammeln und gegen die Seite prüfen.

ALLE ZAHLEN SIND SIMULIERT (synthetische Bevölkerung Sankt Augustin, Modell Version 2).

Die Projektseite (docs/index.html im Repository, https://mlh-audio.github.io/dlr-bewerbung/) ist
eine statische Seite. Dieses Skript rechnet nichts neu. Es liest nur fertige Ergebnisse von
Version 2 und schreibt sie gesammelt nach ergebnisse/website_zahlen_v2.json:

  * Frage 1, Compound in der Stadt (beschreibend): Mittel aus den versiegelten Rohläufen von
    Design A (validierung/hauptlauf_v2_laeufe.csv.gz, Teil „alle“, Gruppe „stadt“, 30 Seeds je
    Zelle). Grundzelle R0 mit Winter-Kopplungen (S = 1), jeder Stressor einzeln, alle zusammen.
  * Frage 2, H-A1/H-A2 (validierung/designA/v2_designA_primaer.csv).
  * Frage 3, Modul B, H-B1 und Wege (validierung/modulB/).
  * Muster M1–M11 auf Version 2 (validierung/muster_v2_ergebnisse.csv).
  * Kennzahlen je Zelle für den Simulationsbetrachter: Y1 und Y2 für Stadt und G1 (192 Zellen).
  * Wenn vorhanden: Sensitivität V2 (Morris, Sobol) und Kipppunkte V2 (13_v2_kipppunkte.py).

Mit --seite PFAD prüft es zusätzlich, ob die Seite dieselben Zahlen zeigt (gerundet wie dort).
Abweichungen werden gemeldet; der Exit-Code ist dann 1.

Aufruf:  .venv/bin/python report/skripte/website_zahlen.py [--seite ../docs/index.html]
Braucht nur die Python-Standardbibliothek.
"""
import argparse
import csv
import gzip
import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ORDNER = Path(__file__).resolve().parents[2]
VAL = ORDNER / "validierung"
ERG = ORDNER / "ergebnisse"
FAKTOREN = "KWHNMAS"
NAMEN = {"K": "Frost −8 °C", "W": "späte Warnung", "H": "Herdenverhalten", "N": "wenig Hilfe",
         "M": "Mobilfunk großflächig aus", "A": "Wasserausfall", "S": "Winter-Kopplungen"}
hinweise = []


def lies(pfad):
    if not pfad.exists():
        hinweise.append(f"fehlt: {pfad.relative_to(ORDNER)}")
        return []
    oeffnen = gzip.open if pfad.suffix == ".gz" else open
    with oeffnen(pfad, "rt", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def zelle(**stufen):
    return "".join(f"{f}{stufen.get(f, 0)}" for f in FAKTOREN)


def zellen_mittel():
    """Mittel je Zelle über die Seeds: Y1 (in Prozentpunkten) und Y2 (Stunden) für Stadt und G1."""
    summe = defaultdict(lambda: [0.0, 0.0, 0])
    for z in lies(VAL / "hauptlauf_v2_laeufe.csv.gz"):
        if z["teil"] != "alle" or z["gruppe"] not in ("stadt", "G1"):
            continue
        s = summe[(z["zelle"], z["gruppe"])]
        s[0] += float(z["Y1"]) * 100
        s[1] += float(z["Y2"])
        s[2] += 1
    return {k: (v[0] / v[2], v[1] / v[2], v[2]) for k, v in summe.items()}


def compound(mittel):
    if not mittel:
        return {}
    y1 = lambda code: mittel[(code, "stadt")][0]  # noqa: E731
    basis = y1(zelle(S=1))
    einzeln = {NAMEN[f]: y1(zelle(S=1, **{f: 1})) - basis for f in "KWHNMA"}
    alle = y1(zelle(K=1, W=1, H=1, N=1, M=1, A=1, S=1)) - basis
    summe = sum(einzeln.values())
    k_mal_a = y1(zelle(S=1, K=1, A=1)) - y1(zelle(S=1, K=1)) - y1(zelle(S=1, A=1)) + basis
    return {"mass": "Y1 Stadt, Prozentpunkte (Anteil schwer mehrfach depriviert)",
            "basis_R0_S": round(basis, 2), "einzeln": {k: round(v, 2) for k, v in einzeln.items()},
            "summe_einzeln": round(summe, 2), "alle_zusammen": round(alle, 2),
            "ueberschuss": round(alle - summe, 2), "ueberschuss_prozent": round(100 * (alle - summe) / summe, 1),
            "frost_mal_wasser": round(k_mal_a, 2)}


def zeile(rows, **filt):
    for r in rows:
        if all(r.get(k) == v for k, v in filt.items()):
            return r
    hinweise.append(f"Zeile nicht gefunden: {filt}")
    return {}


def zahl(r, *spalten):
    return {s: round(float(r[s]), 2) for s in spalten if r.get(s) not in (None, "")}


def sammeln():
    mittel = zellen_mittel()
    prim = lies(VAL / "designA" / "v2_designA_primaer.csv")
    hyp = lies(VAL / "modulB" / "modulb_hypothesen.csv")
    wege = lies(VAL / "modulB" / "modulb_wege.csv")
    muster = lies(VAL / "muster_v2_ergebnisse.csv")
    daten = {
        "hinweis": "Simulierte Daten, Modell Version 2. Erzeugt von report/skripte/website_zahlen.py.",
        "frage1_compound_stadt": compound(mittel),
        "frage2_designA": {h: {**zahl(zeile(prim, hypothese=h), "Delta", "ki_unten", "ki_oben", "delta_schwelle"),
                               "entscheidung": zeile(prim, hypothese=h).get("entscheidung")}
                           for h in ("H-A1", "H-A2")},
        "frage3_modulB": {
            "H-B1_G1_Y2": {**zahl(zeile(hyp, hypothese="H-B1"), "wert", "ki_unten", "ki_oben"),
                           "entscheidung": zeile(hyp, hypothese="H-B1").get("entscheidung")},
            "wege_vorsorge_80": {r["weg"]: round(float(r["beitrag_h"]), 2) for r in wege
                                 if abs(float(r["alpha"]) - 0.8) < 1e-9},
        },
        "muster_v2": {r["id"]: r["ampel_v2"] for r in muster},
        "zellen": {code: [round(mittel[(code, "stadt")][0], 1), round(mittel[(code, "stadt")][1], 1),
                          round(mittel[(code, "G1")][0], 1), round(mittel[(code, "G1")][1], 1)]
                   for code in sorted({c for c, _ in mittel})},
    }
    # Erst in Arbeit bzw. später fertig: nur aufnehmen, wenn die Dateien da sind
    for lage in ("R0", "alle_an"):
        for art in ("morris", "sobol"):
            rows = lies(VAL / f"{art}_ergebnisse_v2_{lage}.csv") if (VAL / f"{art}_ergebnisse_v2_{lage}.csv").exists() else []
            if rows:
                daten.setdefault("sensitivitaet_v2", {})[f"{art}_{lage}"] = rows
    kipp = ERG / "v2_kipppunkte.json"
    if kipp.exists():
        daten["kipppunkte_v2"] = json.loads(kipp.read_text(encoding="utf-8"))
    return daten


def de(x, stellen, vorzeichen=False):
    """Zahl wie auf der Seite: Komma, echtes Minus, optional Plus."""
    t = f"{abs(x):.{stellen}f}".replace(".", ",")
    if x < 0:
        return "−" + t
    return ("+" + t) if vorzeichen else t


def seite_pruefen(daten, pfad):
    roh = Path(pfad).read_text(encoding="utf-8")
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", roh)))
    erwartet = []
    c = daten["frage1_compound_stadt"]
    if c:
        erwartet += [de(c["alle_zusammen"], 1, True), de(c["summe_einzeln"], 1, True),
                     de(c["ueberschuss"], 1, True), de(c["frost_mal_wasser"], 1, True),
                     f"{round(c['ueberschuss_prozent'] / 5) * 5:.0f} %"]
        erwartet += [de(v, 2, True) for v in c["einzeln"].values()]
    a1 = daten["frage2_designA"]["H-A1"]
    if a1:
        erwartet += [de(a1["Delta"], 2, True), f"[{de(a1['ki_unten'], 2)}; {de(a1['ki_oben'], 2, True)}]"]
    b1 = daten["frage3_modulB"]["H-B1_G1_Y2"]
    if b1:
        erwartet += [de(b1["wert"], 1) + " h", f"[{de(b1['ki_unten'], 1)}; {de(b1['ki_oben'], 1)}]"]
    fehlt = [e for e in erwartet if e not in text]
    # Kennzahlen je Zelle: in der Seite als JSON-Tabelle "Zellen-Code":[Y1 Stadt, Y2 Stadt, Y1 G1, Y2 G1]
    abweichend = []
    for code, werte in daten["zellen"].items():
        m = re.search(rf'"{code}":\[([0-9.,\-]+)\]', roh)
        if not m:
            abweichend.append(f"{code}: nicht auf der Seite")
            continue
        seite = [float(x) for x in m.group(1).split(",")]
        if any(abs(s - w) > 0.051 for s, w in zip(seite, werte)):
            abweichend.append(f"{code}: Seite {seite}, Ergebnis {werte}")
    print(f"Seite {pfad}: {len(erwartet) - len(fehlt)}/{len(erwartet)} Kennzahlen gefunden, "
          f"{len(daten['zellen']) - len(abweichend)}/{len(daten['zellen'])} Zellen stimmen.")
    for f in fehlt:
        print("  FEHLT auf der Seite:", f)
    for a in abweichend[:20]:
        print("  ABWEICHUNG:", a)
    return not fehlt and not abweichend


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seite", help="Pfad der gebauten Projektseite (docs/index.html) zum Abgleich")
    args = ap.parse_args()
    daten = sammeln()
    ERG.mkdir(exist_ok=True)
    ziel = ERG / "website_zahlen_v2.json"
    ziel.write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"geschrieben: {ziel.relative_to(ORDNER)}  ({len(daten['zellen'])} Zellen)")
    for h in hinweise:
        print("  Hinweis:", h)
    if args.seite and not seite_pruefen(daten, args.seite):
        sys.exit(1)


if __name__ == "__main__":
    main()
