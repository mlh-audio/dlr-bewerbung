"""
V2 – Kipppunkte, Überlastschwellen und Resilienzkurven auf dem Modell der Version 2
=================================================================================

Die Stellenanzeige verlangt eine „Methodik zur Kritikalitätsbewertung und Identifizierung von
Tipping Points von Verhaltensmustern … während verschiedener Krisen oder Sequenzen von Krisen“.
`05_kipppunkte.py` hat das für Version 1 gezeigt (Ergebnis dort: Überlastschwelle, kein
Kipppunkt). Dieses Skript rechnet dieselbe Frage auf Version 2: synthetische Bevölkerung von
Sankt Augustin (56.060 Personen), V2-Basis (soziales Netz, KRITIS, Einsatzkräfte, Winter-
Kopplungen) und die Zielgrößen Y1/Y2 der Präregistrierung. 05 bleibt für V1 unverändert.

Begriffe (report/kipppunkte_methodik.md):
  * Kipppunkt (dynamisch) = das System springt in einen zweiten, sich selbst erhaltenden
    Zustand und kommt nach einer Störung nicht von allein zurück (Hysterese). Nur wenn der
    Puls-Test (Teil C) das zeigt, sprechen wir von einem Kipppunkt.
  * Überlastschwelle = ab einer Last reicht die Kapazität nicht mehr (Auslastung ≥ 1), die
    Schlange wächst; nach der Störung erholt sich das System aber. Das ist ein Leistungs-
    kriterium aus der Warteschlangentheorie, kein Kipppunkt.
  * Nicht-Linearität = eine Kurve knickt (stückweise lineare Regression mit einem Knick,
    Muggeo 2003): ab ψ steigt die Belastung deutlich schneller.

Teile
  A) Sozialer Einfluss (Kontrollparameter wie in V1, Faktor 0–3) in zwei Lagen: R0 und
     „alle an“ (alle sieben Stressoren aus Design A auf Stufe 1, Kälte K1, Kopplungen S an).
     (i)  Kipp-Wahrscheinlichkeit des Leuchtturms und der Läden je Einzellauf, Logistik per
          Maximum Likelihood, K50 mit Cluster-Bootstrap über Seeds (ganze Kurven ziehen).
          Multiversum der Definition: Dauer 1/3/6 h × Grenze K > 1,0/1,2/1,5.
     (ii) Y2 (Stadt und G1) über den Faktor: Knick-Regression, ψ und Steigungsänderung mit
          Bootstrap-Intervall. Kriterium wie H-B2 der Präreg: Steigungsänderung mit KI ohne 0
          und ≥ 50 % der Anfangssteigung, ψ im Innern des Bereichs.
  B) Einsatzkräfte als Kontrollparameter: Zahl der Rettungswagen 1–6 (ohne Verstärkung).
     Rettungsdienst ist eine klassische Warteschlange; die Überlastschwelle liegt dort, wo
     die mittlere Wartezeit über 1 h steigt. Dazu Y5c (Stunden mit offenem schwerem Notfall).
  C) Puls-Test auf Hysterese (wie validierung/04_hysterese.py, nur auf V2): Der Leuchtturm
     fällt in Stunde 24–30 aus (Kapazität 0). Kehrt die Schlange binnen 12 h nach dem Puls
     auf den Verlauf ohne Puls zurück (gleicher Seed), ist das System monostabil.
     Der Puls wird nur hier eingebaut (abm.kapazitaet_effektiv ersetzt, Schlüssel "_puls" im
     Szenario, damit der Ergebnis-Cache Puls-Läufe getrennt speichert); abm.py bleibt gleich.
  D) Resilienzkurven auf V2: Versorgungs-, Schutz- und Servicegrad je Stunde für R0 und
     „alle an“ mit Kennzahlen nach Poulin & Kane (2021): Tiefe, Dauer unter 95 %, Fläche.

ALLE DATEN SIND SIMULIERT. Erkundend, nicht präregistriert (Präreg V2: Kipppunkte gehören zu
Design C). Ergebnisse zeigen, wie die Methode arbeitet und was das Modell unter seinen
Annahmen sagt, nicht wie sich echte Menschen verhalten.

Ausgabe (ergebnisse/): v2_kipp_laeufe.csv, v2_kipp_logistik.csv, v2_kipp_multiversum.csv,
  v2_kipp_knick.csv, v2_rtw_schwelle.csv, v2_puls.csv, v2_resilienz.csv,
  v2_resilienz_verlauf.csv, v2_kipppunkte.json (für die Website), 26_v2_kipppunkte.png

Starten:  .venv/bin/python 13_v2_kipppunkte.py            (≈ 900 Läufe, rund 15 min mit 8 Prozessen)
          .venv/bin/python 13_v2_kipppunkte.py --schnell  (Rauchtest, ≈ 80 Läufe, schreibt *_rauchtest)
"""
import json
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize

import abm

SCHNELL = "--schnell" in sys.argv
ENDUNG = "_rauchtest" if SCHNELL else ""
ERG = Path(__file__).parent / "ergebnisse"
ERG.mkdir(exist_ok=True)
T0 = time.time()

# ------------------------------------------------------------------------------------------
# Aufbau: V2-Basis wie in Design A
# ------------------------------------------------------------------------------------------
FAKTOREN, BASIS = abm.faktoren_laden()
abm.bevoelkerung_aktivieren(**BASIS["bevoelkerung"])
PARAM, PERSONEN = abm.lade()
LAGEN = {"R0": abm.zelle_szenario({}, FAKTOREN, BASIS),
         "alle an": abm.zelle_szenario({k: 1 for k in ["K", "W", "H", "F", "N", "M", "A", "S"]},
                                       FAKTOREN, BASIS)}
SEEDS = list(range(4)) if SCHNELL else list(range(20))
SOZIAL = [0.0, 1.0, 2.0, 3.0] if SCHNELL else list(np.round(np.arange(0, 3.01, 0.25), 2))
RTW = [1, 2, 4, 6] if SCHNELL else [1, 2, 3, 4, 5, 6]
PULS_SEEDS = SEEDS[:2] if SCHNELL else SEEDS[:10]
PULS_START, PULS_DAUER, FENSTER = 24, 6, 12
B_BOOT = 200 if SCHNELL else 1000
RNG = np.random.default_rng(2026)
HINWEIS = ("Simulierte Daten · V2-Basis · synthetische Bevölkerung Sankt Augustin (56.060) · "
           "erkundend, nicht präregistriert")

# Puls-Test: Leuchtturm in Stunde 24–30 zu. Nur für Szenarien mit "_puls": True.
_ORIGINAL = abm.kapazitaet_effektiv


def _kap_puls(sz, a, h):
    if sz.get("_puls") and a == "anlaufstelle" and PULS_START <= h < PULS_START + PULS_DAUER:
        return 0
    return _ORIGINAL(sz, a, h)


abm.kapazitaet_effektiv = _kap_puls          # gilt auch in den per fork gestarteten Prozessen


def kipp(df, services, dauer, grenze):
    """True, wenn an einem der Services mindestens `dauer` Stunden am Stück K > grenze."""
    for a in services:
        k = df[f"kritikalitaet_{a}"].to_numpy() > grenze
        lauf = 0
        for x in k:
            lauf = lauf + 1 if x else 0
            if lauf >= dauer:
                return True
    return False


# ------------------------------------------------------------------------------------------
# Statistik-Werkzeuge
# ------------------------------------------------------------------------------------------
def logistik_k50(f, y):
    """Logistische Kurve P(y=1 | f) per ML auf Einzelläufe; K50 = −b0/b1. None, wenn keine
    Variation (alle 0 oder alle 1) oder die Steigung nicht positiv ist."""
    f, y = np.asarray(f, float), np.asarray(y, float)
    if y.min() == y.max():
        return None
    # Vollständige Trennung (alle Läufe unter einer Stufe 0, darüber 1): ML existiert nicht
    # (Steigung → ∞). Dann gibt es keinen Punktschätzer, nur das Intervall zwischen den Stufen.
    if f[y == 1].min() > f[y == 0].max():
        return None

    def nll(b):
        z = np.clip(b[0] + b[1] * f, -30, 30)
        return -np.sum(y * z - np.log1p(np.exp(z)))
    r = minimize(nll, x0=[-1.0, 1.0], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-8, "maxiter": 4000})
    b0, b1 = r.x
    if b1 <= 0:
        return None
    return -b0 / b1


def knick_fit(x, y, psi_gitter):
    """Stückweise lineare Regression mit einem Knick bei ψ (Gittersuche, kleinste Quadrate).
    Rückgabe: ψ, Anfangssteigung, Steigungsänderung."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    best = None
    for psi in psi_gitter:
        X = np.column_stack([np.ones_like(x), x, np.maximum(x - psi, 0)])
        b, res, *_ = np.linalg.lstsq(X, y, rcond=None)
        sse = float(((y - X @ b) ** 2).sum())
        if best is None or sse < best[0]:
            best = (sse, psi, b[1], b[2])
    return best[1], best[2], best[3]


def cluster_bootstrap(tab, seed_spalte, funktion, b=B_BOOT):
    """Bootstrap über ganze Seeds (jeder Seed = eine ganze Kurve über alle Stufen, CRN)."""
    seeds = tab[seed_spalte].unique()
    gruppen = {s: tab[tab[seed_spalte] == s] for s in seeds}
    werte = []
    for _ in range(b):
        zug = RNG.choice(seeds, len(seeds), replace=True)
        werte.append(funktion(pd.concat([gruppen[s] for s in zug])))
    return werte


# ==========================================================================================
# A) Sozialer Einfluss
# ==========================================================================================
print(f"A) Sozialer Einfluss {SOZIAL[0]}–{SOZIAL[-1]} × {len(LAGEN)} Lagen × {len(SEEDS)} Seeds ...")
aufg = [({"lage": l, "sozial": f, "seed": s}, {**sz, "sozial_faktor": float(f)}, s)
        for l, sz in LAGEN.items() for f in SOZIAL for s in SEEDS]
plan = [{"seed": s, "szenario": sz, "verlauf": True} for _, sz, s in aufg]
kzA, grA, vlA = abm.plan_rechnen(PARAM, PERSONEN, plan, fortschritt=False)
SERVICES = abm.services_mit_kapazitaet(PARAM)
LAEDEN = [a for a in SERVICES if a != "anlaufstelle"]
zeilen = []
for i, (kenn, _, _) in enumerate(aufg):
    df = vlA[i]
    z = {**kenn}
    for dauer in (1, 3, 6):
        for grenze in (1.0, 1.2, 1.5):
            z[f"kipp_lt_{dauer}h_{grenze}"] = kipp(df, ["anlaufstelle"], dauer, grenze)
            z[f"kipp_laden_{dauer}h_{grenze}"] = kipp(df, LAEDEN, dauer, grenze)
    for a in SERVICES:
        z[f"kmax_{a}"] = float(df[f"kritikalitaet_{a}"].max())
    z["schlange_lt_max"] = float(df["schlange_anlaufstelle"].max()) if "schlange_anlaufstelle" in df else np.nan
    z["versorgungsgrad_min"] = float(df["versorgungsgrad"].min())
    zeilen.append(z)
laeufeA = pd.DataFrame(zeilen)
# Gruppenwerte: plan_rechnen gibt die Gruppentabelle in Aufgaben-Reihenfolge, je Lauf ein Block
_bl = len(grA) // len(aufg)
for mass in ("Y1", "Y2", "Y5c"):
    for gruppe in ("stadt", "G1"):
        werte = []
        for i in range(len(aufg)):
            blk = grA.iloc[i * _bl:(i + 1) * _bl]
            z = blk[(blk.gruppe == gruppe) & (blk.teil == "alle")]
            werte.append(float(z[mass].iloc[0]) if len(z) and mass in z else np.nan)
        laeufeA[f"{mass}_{gruppe}"] = werte
laeufeA.to_csv(ERG / f"v2_kipp_laeufe{ENDUNG}.csv", index=False)

# (i) Logistik und Multiversum
multi = []
for lage in LAGEN:
    t = laeufeA[laeufeA.lage == lage]
    for ort in ("lt", "laden"):
        for dauer in (1, 3, 6):
            for grenze in (1.0, 1.2, 1.5):
                sp = f"kipp_{ort}_{dauer}h_{grenze}"
                p_je = t.groupby("sozial")[sp].mean()
                k50 = logistik_k50(t.sozial, t[sp])
                ki = (np.nan, np.nan)
                if k50 is not None and sp.endswith("_3h_1.0"):
                    bs = [v for v in cluster_bootstrap(t[["seed", "sozial", sp]], "seed",
                                                       lambda d: logistik_k50(d.sozial, d[sp])) if v is not None]
                    if len(bs) > 0.8 * B_BOOT:
                        ki = tuple(np.percentile(bs, [2.5, 97.5]))
                im_bereich = k50 is not None and SOZIAL[0] <= k50 <= SOZIAL[-1]
                multi.append({"lage": lage, "ort": {"lt": "Leuchtturm", "laden": "Läden/Tank/Apotheke"}[ort],
                              "dauer_h": dauer, "grenze_K": grenze,
                              "p_kipp_bei_0": float(p_je.iloc[0]), "p_kipp_bei_1": float(p_je.get(1.0, np.nan)),
                              "p_kipp_bei_3": float(p_je.iloc[-1]),
                              "k50": round(k50, 3) if im_bereich else np.nan,
                              "k50_ki_unten": ki[0], "k50_ki_oben": ki[1],
                              "befund": ("immer gekippt" if p_je.min() >= 0.9 else
                                         "nie gekippt" if p_je.max() == 0 else
                                         "Schwelle im Bereich" if im_bereich else "keine Schwelle im Bereich")})
multi = pd.DataFrame(multi)
multi.to_csv(ERG / f"v2_kipp_multiversum{ENDUNG}.csv", index=False)

# (ii) Knick-Regression für Y2 (Stadt, G1) über den sozialen Faktor
knick = []
PSI = np.round(np.arange(SOZIAL[1], SOZIAL[-2] + 1e-9, 0.05), 2)
for lage in LAGEN:
    t = laeufeA[laeufeA.lage == lage]
    for mass in ("Y2_stadt", "Y2_G1", "Y1_stadt", "Y1_G1"):
        psi, s0, ds = knick_fit(t.sozial, t[mass], PSI)
        bs = np.array(cluster_bootstrap(t[["seed", "sozial", mass]], "seed",
                                        lambda d: knick_fit(d.sozial, d[mass], PSI)))
        ki_psi = np.percentile(bs[:, 0], [2.5, 97.5])
        ki_ds = np.percentile(bs[:, 2], [2.5, 97.5])
        # Kriterium wie H-B2 der Präreg, dazu Mindestrelevanz wie δ der Präreg: Die Kurve muss sich
        # über den ganzen Bereich um mindestens 2 h (Y2) bzw. 2 Pp (Y1) ändern, sonst ist ein
        # „Knick“ in einer fast flachen Kurve bedeutungslos
        delta = 2.0 if mass.startswith("Y2") else 0.02
        spanne = abs(t.groupby("sozial")[mass].mean().iloc[-1] - t.groupby("sozial")[mass].mean().iloc[0])
        nichtlinear = ((ki_ds[0] > 0 or ki_ds[1] < 0) and abs(ds) >= 0.5 * abs(s0)
                       and SOZIAL[0] < psi < SOZIAL[-1] and spanne >= delta)
        mittel = t.groupby("sozial")[mass].mean()
        knick.append({"lage": lage, "mass": mass, "wert_bei_0": mittel.iloc[0], "wert_bei_1": mittel.get(1.0, np.nan),
                      "wert_bei_3": mittel.iloc[-1], "psi": psi, "psi_ki_unten": ki_psi[0], "psi_ki_oben": ki_psi[1],
                      "steigung_vor": s0, "steigungsaenderung": ds,
                      "aenderung_ki_unten": ki_ds[0], "aenderung_ki_oben": ki_ds[1],
                      "art": ("beschleunigt" if ds > 0 else "sättigt") if nichtlinear else "etwa linear",
                      "nichtlinear_nach_kriterium": bool(nichtlinear)})
knick = pd.DataFrame(knick)
knick.to_csv(ERG / f"v2_kipp_knick{ENDUNG}.csv", index=False)
print(f"   fertig nach {time.time() - T0:.0f} s")

# ==========================================================================================
# B) Rettungswagen als Kontrollparameter
# ==========================================================================================
print(f"B) Rettungswagen {RTW} × {len(LAGEN)} Lagen × {len(SEEDS)} Seeds ...")
aufgB = [({"lage": l, "rtw": r, "seed": s},
          {**sz, "rtw_tag": r, "rtw_nacht": r, "rtw_verstaerkung": 0}, s)
         for l, sz in LAGEN.items() for r in RTW for s in SEEDS]
kzB, grB, _ = abm.plan_rechnen(PARAM, PERSONEN, [{"seed": s, "szenario": sz} for _, sz, s in aufgB],
                               fortschritt=False)
_bl = len(grB) // len(aufgB)
zeilen = []
for i, (kenn, _, _) in enumerate(aufgB):
    blk = grB.iloc[i * _bl:(i + 1) * _bl]
    w = lambda g, m: float(blk[(blk.gruppe == g) & (blk.teil == "alle")][m].iloc[0])
    zeilen.append({**kenn, "wartezeit_h": float(kzB.rd_wartezeit_mittel_h.iloc[i]),
                   "ueber_1h": float(kzB.rd_ueber_1h.iloc[i]), "einsaetze": float(kzB.rd_einsaetze.iloc[i]),
                   "wartend_max": float(kzB.rd_wartend_max.iloc[i]),
                   "transporte_offen": float(kzB.rd_transporte_offen.iloc[i]),
                   "Y5c_stadt": w("stadt", "Y5c"), "Y5c_G2": w("G2", "Y5c"), "Y2_stadt": w("stadt", "Y2")})
rtw = pd.DataFrame(zeilen)
rtw_tab = rtw.groupby(["lage", "rtw"]).agg(wartezeit_h=("wartezeit_h", "mean"), ueber_1h=("ueber_1h", "mean"),
                                           wartend_max=("wartend_max", "mean"), Y5c_stadt=("Y5c_stadt", "mean"),
                                           Y5c_G2=("Y5c_G2", "mean"), Y2_stadt=("Y2_stadt", "mean"),
                                           transporte_offen=("transporte_offen", "mean")).reset_index()


def rtw_schwelle(d):
    """Kleinste RTW-Zahl, bei der die mittlere Wartezeit unter 1 h liegt (Überlastschwelle)."""
    m = d.groupby("rtw").wartezeit_h.mean()
    ok = m[m < 1.0]
    return float(ok.index.min()) if len(ok) else np.nan


schwellen_rtw = {}
for lage in LAGEN:
    t = rtw[rtw.lage == lage]
    bs = [v for v in cluster_bootstrap(t[["seed", "rtw", "wartezeit_h"]], "seed", rtw_schwelle) if np.isfinite(v)]
    schwellen_rtw[lage] = {"rtw_noetig": rtw_schwelle(t),
                           "ki": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))] if bs else None}
rtw_tab.to_csv(ERG / f"v2_rtw_schwelle{ENDUNG}.csv", index=False)
print(f"   fertig nach {time.time() - T0:.0f} s")

# ==========================================================================================
# B2) Kapazität des Leuchtturms als Kontrollparameter (wie viel Reserve hat er?)
# ==========================================================================================
KAP_F = [1.0, 0.5, 0.25] if SCHNELL else [1.0, 0.75, 0.6, 0.5, 0.45, 0.4, 0.35, 0.3, 0.25]
KAP_LAGEN = [("R0, sozial 1", LAGEN["R0"], 1.0), ("alle an, sozial 1", LAGEN["alle an"], 1.0),
             ("alle an, sozial 3", LAGEN["alle an"], 3.0)]
print(f"B2) Leuchtturm-Kapazität {KAP_F} × {len(KAP_LAGEN)} Lagen × {len(SEEDS)} Seeds ...")


def mit_kap(sz, faktor):
    kap = dict(abm.szenario_zusammenbauen(sz)["kapazitaet"])
    kap["anlaufstelle"] = kap["anlaufstelle"] * faktor
    return {**sz, "kapazitaet": kap}


aufgK = [({"lage": n, "kap": k, "seed": s}, {**mit_kap(sz, k), "sozial_faktor": f}, s)
         for n, sz, f in KAP_LAGEN for k in KAP_F for s in SEEDS]
kzK, grK, vlK = abm.plan_rechnen(PARAM, PERSONEN, [{"seed": s, "szenario": sz, "verlauf": True} for _, sz, s in aufgK],
                                 fortschritt=False)
_bl = len(grK) // len(aufgK)
zeilen = []
for i, (kenn, _, _) in enumerate(aufgK):
    blk = grK.iloc[i * _bl:(i + 1) * _bl]
    w = lambda g, m: float(blk[(blk.gruppe == g) & (blk.teil == "alle")][m].iloc[0])
    zeilen.append({**kenn, "kipp_lt": kipp(vlK[i], ["anlaufstelle"], 3, 1.0),
                   "kmax_lt": float(vlK[i]["kritikalitaet_anlaufstelle"].max()),
                   "Y2_stadt": w("stadt", "Y2"), "Y2_G1": w("G1", "Y2"), "Y1_stadt": w("stadt", "Y1")})
kapt = pd.DataFrame(zeilen)
kap_tab = kapt.groupby(["lage", "kap"]).agg(p_kipp=("kipp_lt", "mean"), kmax=("kmax_lt", "mean"),
                                            Y2_stadt=("Y2_stadt", "mean"), Y2_G1=("Y2_G1", "mean"),
                                            Y1_stadt=("Y1_stadt", "mean")).reset_index()
kap_k50 = {}
for n, _, _ in KAP_LAGEN:
    t = kapt[kapt.lage == n].assign(minus_kap=lambda d: -d.kap)   # steigende Last = sinkende Kapazität
    k = logistik_k50(t.minus_kap, t.kipp_lt)
    ki = None
    if k is not None:
        bs = [v for v in cluster_bootstrap(t[["seed", "minus_kap", "kipp_lt"]], "seed",
                                           lambda d: logistik_k50(d.minus_kap, d.kipp_lt)) if v is not None]
        if len(bs) > 0.8 * B_BOOT:
            ki = [float(-np.percentile(bs, 97.5)), float(-np.percentile(bs, 2.5))]
    p_je = t.groupby("kap").kipp_lt.mean()
    ueber = p_je[p_je >= 0.5].index.max() if (p_je >= 0.5).any() else None   # größte Kapazität, die kippt
    unter = p_je[p_je < 0.5].index.min() if (p_je < 0.5).any() else None     # kleinste, die hält
    kap_k50[n] = {"kapazitaet_k50": (float(-k) if k is not None and KAP_F[-1] <= -k <= KAP_F[0] else None), "ki": ki,
                  "kippt_bis_kapazitaet": None if ueber is None else float(ueber),
                  "haelt_ab_kapazitaet": None if unter is None else float(unter)}
kap_tab.to_csv(ERG / f"v2_leuchtturm_kapazitaet{ENDUNG}.csv", index=False)
print(f"   fertig nach {time.time() - T0:.0f} s")

# ==========================================================================================
# C) Puls-Test am Leuchtturm
# ==========================================================================================
PULS = "--puls" in sys.argv     # die Validierung rechnet den Puls-Test auf V2 (validierung/04_hysterese.py)
print("C) Puls-Test ..." if PULS else "C) Puls-Test übersprungen (--puls; die Validierung rechnet ihn auf V2)")
PULS_STUFEN = [("R0, sozial 1", {**LAGEN["R0"], "sozial_faktor": 1.0}),
               ("R0, sozial 3", {**LAGEN["R0"], "sozial_faktor": 3.0}),
               ("alle an, sozial 1", {**LAGEN["alle an"], "sozial_faktor": 1.0}),
               ("alle an, sozial 3", {**LAGEN["alle an"], "sozial_faktor": 3.0}),
               ("alle an, sozial 3, halbe Kapazität",
                {**LAGEN["alle an"], "sozial_faktor": 3.0,
                 "kapazitaet": {**LAGEN["alle an"].get("kapazitaet", {}),
                                "anlaufstelle": abm.szenario_zusammenbauen(LAGEN["alle an"])["kapazitaet"]["anlaufstelle"] / 2}})]
aufgC = [({"stufe": n, "puls": p, "seed": s}, {**sz, "_puls": p}, s)
         for n, sz in PULS_STUFEN for p in (False, True) for s in PULS_SEEDS] if PULS else []
vlC = abm.plan_rechnen(PARAM, PERSONEN, [{"seed": s, "szenario": sz, "verlauf": True} for _, sz, s in aufgC],
                       fortschritt=False)[2] if PULS else {}
puls = []
ende = PULS_START + PULS_DAUER
for n, _ in (PULS_STUFEN if PULS else []):
    for s in PULS_SEEDS:
        i0 = next(i for i, (k, _, _) in enumerate(aufgC) if k == {"stufe": n, "puls": False, "seed": s})
        i1 = next(i for i, (k, _, _) in enumerate(aufgC) if k == {"stufe": n, "puls": True, "seed": s})
        a, b = vlC[i0].set_index("stunde"), vlC[i1].set_index("stunde")
        q0, q1 = a.schlange_anlaufstelle, b.schlange_anlaufstelle
        diff = (q1 - q0).abs()
        grenze = max(0.1 * q0.max(), 5.0)
        nach = diff.loc[ende:]
        zurueck = nach[nach < grenze]
        stunde_zurueck = int(zurueck.index.min()) if len(zurueck) else None
        puls.append({"stufe": n, "seed": s, "schlange_spitze_ohne": float(q0.max()),
                     "schlange_spitze_puls": float(q1.loc[PULS_START:ende + 1].max()),
                     "stunden_bis_zurueck": (stunde_zurueck - ende) if stunde_zurueck is not None else None,
                     "zurueck_binnen_12h": stunde_zurueck is not None and stunde_zurueck - ende <= FENSTER,
                     "versorgungsgrad_diff_h72": float(b.versorgungsgrad.iloc[-1] - a.versorgungsgrad.iloc[-1])})
puls = pd.DataFrame(puls, columns=["stufe", "seed", "schlange_spitze_ohne", "schlange_spitze_puls",
                                   "stunden_bis_zurueck", "zurueck_binnen_12h", "versorgungsgrad_diff_h72"])
puls_tab = puls.groupby("stufe").agg(spitze_ohne=("schlange_spitze_ohne", "mean"),
                                     spitze_puls=("schlange_spitze_puls", "mean"),
                                     stunden_bis_zurueck_max=("stunden_bis_zurueck", "max"),
                                     anteil_zurueck=("zurueck_binnen_12h", "mean"),
                                     versorgungsgrad_diff_h72=("versorgungsgrad_diff_h72", "mean")).reset_index()
puls_tab.to_csv(ERG / f"v2_puls{ENDUNG}.csv", index=False)
print(f"   fertig nach {time.time() - T0:.0f} s")

# ==========================================================================================
# D) Resilienzkurven (aus Teil A). Je Lage zählt ihr eigener sozialer Faktor: R0 = 1, „alle an“ = 2,
#    weil dort das Herdenverhalten dazugehört (bis 26.12.2026 stand hier fälschlich überall 1).
# ==========================================================================================
SCHWELLE_R = 0.95
res, verl = [], []
for lage in LAGEN:
    idx = [i for i, (k, _, _) in enumerate(aufg) if k["lage"] == lage and k["sozial"] == float(LAGEN[lage].get("sozial_faktor", 1.0))]
    for mass in ("versorgungsgrad", "schutzgrad", "servicegrad"):
        kurven = np.array([vlA[i][mass].to_numpy() for i in idx])
        kz_l = [{"tiefe": 1 - q.min(), "dauer_h": int((q < SCHWELLE_R).sum()), "flaeche_h": float((1 - q).sum())}
                for q in kurven]
        k = pd.DataFrame(kz_l)
        res.append({"lage": lage, "mass": mass,
                    **{f"{c}": k[c].mean() for c in k},
                    **{f"{c}_ki_unten": np.percentile(k[c], 2.5) for c in k},
                    **{f"{c}_ki_oben": np.percentile(k[c], 97.5) for c in k}})
        st = vlA[idx[0]]["stunde"].to_numpy()
        verl.append(pd.DataFrame({"lage": lage, "mass": mass, "stunde": st, "mittel": kurven.mean(0),
                                  "p05": np.percentile(kurven, 5, axis=0), "p95": np.percentile(kurven, 95, axis=0)}))
res = pd.DataFrame(res)
res.to_csv(ERG / f"v2_resilienz{ENDUNG}.csv", index=False)
verl = pd.concat(verl)
verl.to_csv(ERG / f"v2_resilienz_verlauf{ENDUNG}.csv", index=False)

# ==========================================================================================
# Abbildung
# ==========================================================================================
FARBE = {"R0": "#1f77b4", "alle an": "#d62728"}
fig, ax = plt.subplots(2, 2, figsize=(13, 9))
a = ax[0, 0]
for lage in LAGEN:
    t = laeufeA[laeufeA.lage == lage]
    a.plot(t.groupby("sozial")["kipp_lt_3h_1.0"].mean(), "-o", color=FARBE[lage], label=f"Leuchtturm, {lage}")
    a.plot(t.groupby("sozial")["kipp_laden_3h_1.0"].mean(), "--s", color=FARBE[lage], alpha=0.6,
           label=f"Läden/Tank/Apotheke, {lage}")
a.set(xlabel="sozialer Einfluss (Faktor auf den geschätzten Effekt)", ylabel="Anteil Läufe mit ≥ 3 h Überlast (K > 1)",
      title="A  Überlast über den sozialen Einfluss", ylim=(-0.03, 1.03))
a.legend(fontsize=8)
a = ax[0, 1]
for lage in LAGEN:
    t = laeufeA[laeufeA.lage == lage]
    for mass, stil in (("Y2_stadt", "-o"), ("Y2_G1", "--s")):
        m = t.groupby("sozial")[mass]
        a.errorbar(m.mean().index, m.mean(), 1.96 * m.std() / np.sqrt(m.count()),
                   fmt=stil, color=FARBE[lage], capsize=2,
                   label=f"{'Stadt' if mass.endswith('stadt') else 'G1 allein ab 75'}, {lage}")
a.set(xlabel="sozialer Einfluss", ylabel="Y2: Mangelstunden je Person (72 h)", title="A  Belastung über den sozialen Einfluss")
a.legend(fontsize=8)
a = ax[1, 0]
for lage in LAGEN:
    t = rtw_tab[rtw_tab.lage == lage]
    a.plot(t.rtw, t.wartezeit_h, "-o", color=FARBE[lage], label=f"Wartezeit, {lage}")
a.axhline(1.0, color="grey", lw=0.8, ls=":")
a.set(xlabel="Rettungswagen im Dienst (ganz Sankt Augustin, ohne Verstärkung)", ylabel="mittlere Wartezeit (h)",
      title="B  Überlastschwelle Rettungsdienst", yscale="log")
a2 = a.twinx()
for lage in LAGEN:
    t = rtw_tab[rtw_tab.lage == lage]
    a2.plot(t.rtw, t.Y5c_stadt, ":^", color=FARBE[lage], alpha=0.6, label=f"Y5c Stadt, {lage}")
a2.set_ylabel("Y5c: Stunden mit offenem schwerem Notfall je 1.000")
a.legend(fontsize=8, loc="upper right"); a2.legend(fontsize=8, loc="center right")
a = ax[1, 1]
for lage in LAGEN:
    for mass, stil in (("versorgungsgrad", "-"), ("schutzgrad", "--")):
        t = verl[(verl.lage == lage) & (verl.mass == mass)]
        a.plot(t.stunde, t.mittel, stil, color=FARBE[lage], label=f"{mass}, {lage}")
        a.fill_between(t.stunde, t.p05, t.p95, color=FARBE[lage], alpha=0.12)
a.set(xlabel="Stunde des Stromausfalls", ylabel="Anteil der Bevölkerung", title="D  Resilienzkurven (5–95 % der Läufe)",
      ylim=(0, 1.02))
a.legend(fontsize=8)
fig.suptitle("Version 2: Schwellen statt Kipppunkte? Sozialer Einfluss, Rettungsdienst, Resilienz", fontsize=12)
fig.text(0.5, 0.005, HINWEIS, ha="center", fontsize=8, color="grey")
fig.tight_layout(rect=(0, 0.02, 1, 0.96))
fig.savefig(ERG / f"26_v2_kipppunkte{ENDUNG}.png", dpi=150)

# ==========================================================================================
# Zusammenfassung (für Website und Bericht)
# ==========================================================================================
haupt = multi[(multi.dauer_h == 3) & (multi.grenze_K == 1.0)]
zus = {"hinweis": HINWEIS, "seeds": len(SEEDS), "sozial_raster": SOZIAL, "laufzeit_s": round(time.time() - T0),
       "kipp_haupt": haupt.replace({np.nan: None}).to_dict("records"),
       "multiversum_befunde": multi.groupby(["lage", "ort"]).befund.value_counts().unstack(fill_value=0)
                              .reset_index().to_dict("records"),
       "knick": knick.replace({np.nan: None}).to_dict("records"),
       "rtw": rtw_tab.to_dict("records"), "rtw_schwelle": schwellen_rtw,
       "leuchtturm_kapazitaet": kap_tab.to_dict("records"), "leuchtturm_k50": kap_k50,
       "puls": puls_tab.replace({np.nan: None}).to_dict("records"),
       "resilienz": res.to_dict("records")}
(ERG / f"v2_kipppunkte{ENDUNG}.json").write_text(json.dumps(zus, ensure_ascii=False, indent=1, default=float),
                                                encoding="utf-8")
print(haupt[["lage", "ort", "p_kipp_bei_0", "p_kipp_bei_1", "p_kipp_bei_3", "k50", "k50_ki_unten", "k50_ki_oben", "befund"]].to_string())
print(knick.round(3).to_string())
print(rtw_tab.round(3).to_string()); print(schwellen_rtw)
print(kap_tab.round(3).to_string()); print(kap_k50)
print(puls_tab.round(3).to_string())
print(res.round(3).to_string())
print(f"Laufzeit {time.time() - T0:.0f} s")
