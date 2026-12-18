"""
SCHRITT 6 – Simulationsbasierte Power-Analyse
=============================================

Frage: Wie viele Befragte (N) und wie viele Vignetten pro Person (V) braucht man,
um zwei Größen zuverlässig zu schätzen, von denen das agentenbasierte Modell
besonders stark abhängt?

  1. beta_nachbarn      – der soziale Einfluss. Laut 05_kipppunkte.py (Paket C) liegt
                          der Stromausfall beim geschätzten Wert UNTER dem
                          Kipppunkt (siehe ergebnisse/kipppunkte.csv; mit Mobilfunk-
                          ausfall und Kältewelle liegt er schon darunter). Schon ein um 20–25 % zu niedrig geschätztes
                          beta_nachbarn kann also "kein Kippen" vortäuschen – daher
                          das ±20-%-Präzisionskriterium unten.
  2. game_verschiebung  – um wie viel (cloglog-Einheiten) Menschen im Serious Game
                          früher handeln, als sie im Fragebogen angeben
                          (Absichts-Verhaltens-Lücke).

WARUM SIMULATIONSBASIERT?
Für ein diskretes Hazardmodell (cloglog) mit Messwiederholung, zwei Datenquellen und dem
Selektionseffekt im Game-Log (wer handelt, scheidet aus) gibt es keine einfache
Formel wie bei einem t-Test (G*Power hilft hier nicht). Also machen wir es
"brute force":

  für jede Design-Variante (N, V):
      wiederhole R-mal:
          1. Daten simulieren – mit bekannten "wahren" Parametern
          2. dasselbe Modell schätzen wie in 02_auswertung.py
          3. notieren: Schätzwert, Standardfehler, 95-%-Konfidenzintervall
      Power      = Anteil der Läufe, in denen das KI die 0 NICHT enthält
      Präzision  = Anteil der Läufe, in denen der Schätzwert höchstens ±20 % vom
                   wahren Wert abweicht ("zuverlässig")

Das ist dasselbe Prinzip wie z. B. das R-Paket simr für lme4-Modelle.

ZWEI ANNAHMEN-WELTEN
  - "wie simuliert":  die wahren Werte aus daten/wahre_parameter.json
                      (beta_nachbarn = 2.5, game_verschiebung = 0.6)
  - "konservativ":    beide Effekte halbiert. Die "wahren" Werte sind von uns
                      erfunden; ein seriöser Studienplan prüft deshalb auch, ob das
                      Design reicht, falls der echte Effekt kleiner ist.

DESIGN (seit der PMT/PADM-Erweiterung, wie 01_survey_simulieren.py)
  - 32 Vignettentypen (4 Warnkanäle × Umweltreiz ja/nein × 4 Nachbarschaftsanteile),
    jede Person bekommt V verschiedene davon
  - je Vignette 5 Zeiträume (0–3, 3–12, 12–24, 24–48, 48–72 h) statt "in der Stunde
    danach"; ausgewertet wird das Risiko-Set bis zum ersten "ja"
  - Serious Game: eine Zeile pro Stunde, bis die Person handelt

SCHÄTZUNG
Derselbe Schätzer wie in 02_auswertung.py (hazard_modell.py): diskretes Hazardmodell
mit cloglog-Link, die Länge des Zeitraums geht exakt ein (Σ h^β_logh), plus
Random Intercept je Person, mit Gauß-Hermite-Quadratur herausintegriert. In R
entspräche das grob glmer(handeln ~ ... + offset(log(intervall_h)),
family = binomial("cloglog"), nAGQ = 15).

Aufruf:
    .venv/bin/python 06_power_analyse.py              # Standard, ca. 5 Minuten (parallel auf allen Kernen)
    .venv/bin/python 06_power_analyse.py --schnell    # Rauchtest, < 1 Minute
    .venv/bin/python 06_power_analyse.py -r 200       # genauer, dauert länger
    .venv/bin/python 06_power_analyse.py --nur-grafik # nur die Grafik aus der CSV neu zeichnen

Erzeugt:
    ergebnisse/10_power_analyse.png
    ergebnisse/power_analyse.csv

ALLE DATEN SIND SIMULIERT. Das Ergebnis ist eine Planungsgrundlage unter den
getroffenen Annahmen, keine Aussage über echtes Verhalten.
"""
import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

# Jeder Prozess rechnet nur mit einem Kern; parallelisiert wird über die Design-
# Varianten (siehe main). Muss VOR dem Import von numpy gesetzt werden.
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import hazard_modell as hz

ORDNER = Path(__file__).parent
DATEN, ERG = ORDNER / "daten", ORDNER / "ergebnisse"
ERG.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Design der Studie – identisch mit 01_survey_simulieren.py bzw. dem Fragebogen
# (survey/variablen_pmt_padm.md): Zeiträume statt "Stunde danach", 32 Vignettentypen
# ---------------------------------------------------------------------------
INTERVALL_ENDE = np.array([3, 12, 24, 48, 72])     # jede Vignette: 5 Zeiträume
INTERVALL_VON = np.array([0, 3, 12, 24, 48])
WARNKANAELE = ["keine", "app", "sirene", "nachbar"]
NACHBARN = np.array([0.0, 0.25, 0.5, 0.75])
SPIEL_STUNDEN = 72                         # Serious Game: 72 h, eine Entscheidung pro Stunde

# Prädiktoren wie in 02_auswertung.py (Spalten der Designmatrix X; log_stunde und
# log σ hängt hazard_modell.py selbst an)
PERSON_MERKMALE = ["bedrohung", "bewaeltigung", "bedrohung_x_bewaeltigung", "vertrauen_behoerden_c",
                   "vorrat_tage", "kinder", "mobil_eingeschraenkt", "pflege", "strom_geraet"]
SITUATION = ["nachbarn", "warnkanal_app", "warnkanal_sirene", "warnkanal_nachbar", "umwelt"]
PRAEDIKTOREN = ["Intercept"] + SITUATION + PERSON_MERKMALE + ["game"]
I_NACHBARN, I_GAME = PRAEDIKTOREN.index("nachbarn"), PRAEDIKTOREN.index("game")

# Zielkriterium für "zuverlässig": mindestens 80 % der Läufe innerhalb ±20 %
ZIEL_ANTEIL, TOLERANZ = 0.80, 0.20


# ---------------------------------------------------------------------------
# 1) Daten simulieren
# ---------------------------------------------------------------------------
def simuliere_datensatz(n, v, wahr, personen_pool, rng):
    """Erzeugt einen kompletten Datensatz: N Personen, je V Vignetten à 5 Zeiträume,
    plus Serious-Game-Log. Gleiche Logik wie 01_survey_simulieren.py (diskretes
    Hazardmodell, cloglog), nur vektorisiert, damit hunderte Wiederholungen schnell gehen.

    Personenmerkmale werden aus den (simulierten) Befragten in personen_skalen.csv
    mit Zurücklegen gezogen ("parametrischer Bootstrap" der Kovariaten).
    Rückgabe: hazard_modell.Daten (nur das Risiko-Set, wie in 02)."""
    b = wahr["handeln"]
    idx = rng.integers(0, len(personen_pool), n)
    p = {k: personen_pool[k].to_numpy()[idx] for k in PERSON_MERKMALE}
    u = rng.normal(0, wahr["sd_person"], n)          # Random Intercept jeder Person
    eta_person = b["Intercept"] + u + sum(b[k] * p[k] for k in PERSON_MERKMALE)
    b_h = b["log_stunde"]

    # --- Survey: V verschiedene der 32 Vignettentypen pro Person, je 5 Zeiträume
    typ = np.argsort(rng.random((n, 32)), axis=1)[:, :v]          # 0 … 31, ohne Zurücklegen
    kanal = typ // 8
    umwelt = (typ // 4) % 2
    nachbarn = NACHBARN[typ % 4]
    wk = np.array([0.0, b["warnkanal_app"], b["warnkanal_sirene"], b["warnkanal_nachbar"]])[kanal]
    eta_v = eta_person[:, None] + wk + b["umwelt"] * umwelt + b["nachbarn"] * nachbarn   # (N, V)
    # Summe der Stundenraten je Zeitraum: Σ_h h^b_h  (exakt, wie in hazard_modell.py)
    S = np.array([np.sum(np.arange(a + 1, e + 1) ** b_h) for a, e in zip(INTERVALL_VON, INTERVALL_ENDE)])
    p_int = -np.expm1(-np.exp(eta_v)[:, :, None] * S[None, None, :])                    # (N, V, 5)
    y_s = rng.random(p_int.shape) < p_int
    # Risiko-Set: bis einschließlich zum ersten "ja" je Vignette
    vorher_ja = np.cumsum(y_s, axis=2) - y_s
    im_risiko = vorher_ja == 0
    pers_s = np.broadcast_to(np.arange(n)[:, None, None], y_s.shape)[im_risiko]
    v_idx = np.broadcast_to(np.arange(v)[None, :, None], y_s.shape)[im_risiko]
    t_idx = np.broadcast_to(np.arange(5)[None, None, :], y_s.shape)[im_risiko]

    # --- Serious Game: 72 Stunden, Textwarnung ab Stunde 12, bis die Person handelt
    h = np.arange(1, SPIEL_STUNDEN + 1)
    w_g = (h >= 12).astype(float)
    nb_g = np.minimum(0.75, h / 96)
    eta_g = (eta_person[:, None] + b_h * np.log(h) + b["warnkanal_app"] * w_g
             + b["nachbarn"] * nb_g + wahr["game_verschiebung"])
    handelt = rng.random(eta_g.shape) < -np.expm1(-np.exp(eta_g))
    erste = np.where(handelt.any(1), handelt.argmax(1), SPIEL_STUNDEN - 1)
    laenge = erste + 1
    im_log = h[None, :] <= laenge[:, None]
    y_g = (h[None, :] == laenge[:, None]) & handelt[np.arange(n), erste][:, None]
    pers_g = np.repeat(np.arange(n), laenge)
    stunde_g = np.tile(h, (n, 1))[im_log]

    def spalten(prs, nb, k, um, game):
        m = len(prs)
        return np.column_stack([np.ones(m), nb, k == 1, k == 2, k == 3, um]
                               + [p[c][prs] for c in PERSON_MERKMALE] + [np.full(m, game)]).astype(float)
    X = np.vstack([spalten(pers_s, nachbarn[pers_s, v_idx], kanal[pers_s, v_idx], umwelt[pers_s, v_idx], 0),
                   spalten(pers_g, np.minimum(0.75, stunde_g / 96), np.where(stunde_g >= 12, 1, 0),
                           np.zeros(len(pers_g)), 1)])
    y = np.concatenate([y_s[im_risiko], y_g[im_log]]).astype(float)
    von = np.concatenate([INTERVALL_VON[t_idx], stunde_g - 1])
    bis = np.concatenate([INTERVALL_ENDE[t_idx], stunde_g])
    person = np.concatenate([pers_s, pers_g])
    return hz.Daten(X, y, von, bis, person, PRAEDIKTOREN)


# ---------------------------------------------------------------------------
# 2) Schätzen: diskretes Hazardmodell mit Random Intercept (hazard_modell.py,
#    derselbe Schätzer wie in 02_auswertung.py)
# ---------------------------------------------------------------------------
def schaetze(d):
    """Maximum Likelihood + Standardfehler. theta = (β je Spalte von X, β_logh, log σ)."""
    fit = hz.schaetzen(d)
    return fit["theta"], fit["se"], fit["konvergiert"]


# ---------------------------------------------------------------------------
# 3) Simulationsschleife über alle Design-Varianten
# ---------------------------------------------------------------------------
def welt(wahr, faktor):
    """Kopie der wahren Parameter, beta_nachbarn und Game-Verschiebung mit faktor skaliert."""
    w = json.loads(json.dumps(wahr))
    w["handeln"]["nachbarn"] *= faktor
    w["game_verschiebung"] *= faktor
    return w


def zelle(n, v, w, welt_name, r, seed):
    """R Wiederholungen für ein Design (n, v) -> eine Zeile pro Wiederholung.
    Läuft in einem eigenen Prozess; deshalb liest jede Zelle die Personen selbst ein
    und bekommt einen eigenen Seed (reproduzierbar, aber unabhängig von den anderen)."""
    personen_pool = pd.read_csv(DATEN / "personen_skalen.csv")
    rng = np.random.default_rng(seed)
    zeilen = []
    for i in range(r):
        d = simuliere_datensatz(n, v, w, personen_pool, rng)
        theta, se, ok = schaetze(d)
        for name, j, wahr_wert in [("beta_nachbarn", I_NACHBARN, w["handeln"]["nachbarn"]),
                                   ("game_verschiebung", I_GAME, w["game_verschiebung"])]:
            zeilen.append({"welt": welt_name, "n_personen": n, "vignetten": v, "lauf": i,
                           "parameter": name, "wahr": wahr_wert, "schaetzung": theta[j],
                           "se": se[j], "konvergiert": ok, "sd_person_hat": np.exp(theta[-1])})
    return zeilen


def selbsttest(wahr, personen_pool, rng):
    """Prüft vor dem eigentlichen Lauf, ob der Schätzer die wahren Werte bei einer
    großen Stichprobe wiederfindet (Parameter Recovery, wie in 02)."""
    d = simuliere_datensatz(3000, 3, wahr, personen_pool, rng)
    t0 = time.time()
    theta, se, ok = schaetze(d)
    namen = PRAEDIKTOREN + ["log_stunde", "sd_person"]
    wahr_d = dict(wahr["handeln"], game=wahr["game_verschiebung"], sd_person=wahr["sd_person"])
    werte = list(theta[:-1]) + [np.exp(theta[-1])]
    print(f"Selbsttest (N = 3000, V = 3, {len(d.y)} Zeilen, {time.time() - t0:.1f} s, konvergiert: {ok})")
    print(f"   {'Parameter':26s} {'wahr':>7s} {'geschätzt':>10s} {'SE':>6s}")
    for name, t, s in zip(namen, werte, se):
        print(f"   {name:26s} {wahr_d[name]:7.2f} {t:10.2f} {s:6.2f}")


def main():
    ap = argparse.ArgumentParser(description="Simulationsbasierte Power-Analyse")
    ap.add_argument("-r", "--wiederholungen", type=int, default=100,
                    help="Simulationsläufe pro Design-Variante (Standard 100)")
    ap.add_argument("--schnell", action="store_true", help="Rauchtest mit wenigen Läufen")
    ap.add_argument("--nur-grafik", action="store_true",
                    help="nichts simulieren, Grafik aus ergebnisse/power_analyse.csv neu zeichnen")
    args = ap.parse_args()
    if args.nur_grafik:
        tab = pd.read_csv(ERG / "power_analyse.csv")
        zeichne(tab, int(tab.laeufe.max()))
        print("Grafik neu gezeichnet: ergebnisse/10_power_analyse.png")
        return
    r = 5 if args.schnell else args.wiederholungen
    # Der Rauchtest soll die echten Ergebnisse nicht überschreiben -> eigene Dateinamen
    endung = "_rauchtest" if args.schnell else ""

    wahr = json.loads((DATEN / "wahre_parameter.json").read_text())
    personen_pool = pd.read_csv(DATEN / "personen_skalen.csv")
    rng = np.random.default_rng(6923)
    selbsttest(wahr, personen_pool, rng)

    # Design-Gitter: N Befragte × V Vignetten (je 5 Zeiträume)
    n_werte = [100, 200, 400, 800, 1600]
    v_werte = [1, 2, 3, 5]
    plan = [(n, v, "wie simuliert", 1.0) for n in n_werte for v in v_werte]
    plan += [(n, 3, "konservativ (Effekte halbiert)", 0.5) for n in n_werte]

    # Die Design-Varianten sind voneinander unabhängig -> parallel auf allen Kernen.
    # Große N zuerst starten, damit am Ende nicht ein einzelner langer Job übrig bleibt.
    plan.sort(key=lambda z: -z[0] * z[1])
    kerne = max(1, (os.cpu_count() or 2) - 1)
    print(f"\nPower-Analyse: {len(plan)} Design-Varianten × {r} Läufe auf {kerne} Kernen")
    t0, zeilen = time.time(), []
    with ProcessPoolExecutor(kerne) as pool:
        jobs = [pool.submit(zelle, n, v, welt(wahr, faktor), name, r, 6923 + k)
                for k, (n, v, name, faktor) in enumerate(plan)]
        for k, ((n, v, name, _), job) in enumerate(zip(plan, jobs), 1):
            zeilen += job.result()
            print(f"   [{k:2d}/{len(plan)}] {name:32s} N = {n:5d}, V = {v}   ({time.time() - t0:5.0f} s)")
    roh = pd.DataFrame(zeilen)

    # --- Zusammenfassen: Power, Präzision, Verzerrung je Design ---------------
    # Statistikprüfung S1 (Nachtrag 10): Power nur über Läufe mit gültigem Standardfehler;
    # Läufe ohne Konvergenz/SE zählen NICHT als "kein Effekt gefunden" (Konvergenzrate getrennt)
    gueltig = roh.konvergiert & np.isfinite(roh.se)
    roh["ki_ohne_null"] = np.where(gueltig, (roh.schaetzung - 1.96 * roh.se > 0)
                                   | (roh.schaetzung + 1.96 * roh.se < 0), np.nan)
    roh["innerhalb_20"] = (roh.schaetzung - roh.wahr).abs() <= TOLERANZ * roh.wahr.abs()
    tab = (roh.groupby(["welt", "parameter", "n_personen", "vignetten"])
              .agg(wahr=("wahr", "first"), mittel_schaetzung=("schaetzung", "mean"),
                   sd_schaetzung=("schaetzung", "std"), mittlerer_se=("se", "mean"),
                   # power: Mittel über gültige Läufe (NaN ausgelassen)
                   power=("ki_ohne_null", "mean"), praezision_20=("innerhalb_20", "mean"),
                   konvergiert=("konvergiert", "mean"), laeufe=("lauf", "count"))
              .reset_index())
    tab["verzerrung"] = tab.mittel_schaetzung - tab.wahr
    tab.round(4).to_csv(ERG / f"power_analyse{endung}.csv", index=False)

    # --- Empfehlung: kleinstes N, das das Ziel erreicht -----------------------
    print(f"\nKleinstes N, bei dem ≥ {ZIEL_ANTEIL:.0%} der Schätzungen innerhalb ±{TOLERANZ:.0%} liegen:")
    for (wn, par, v), g in tab.groupby(["welt", "parameter", "vignetten"]):
        ok = g[g.praezision_20 >= ZIEL_ANTEIL]
        txt = f"N = {ok.n_personen.min()}" if len(ok) else f"> {g.n_personen.max()} (nicht erreicht)"
        print(f"   {wn:32s} {par:18s} V = {v}:  {txt}")
    print("\nPower (95-%-KI schließt 0 aus), konservative Welt, V = 3:")
    kons = tab[tab.welt.str.startswith("konservativ")]
    for par, g in kons.groupby("parameter"):
        print(f"   {par:18s} " + "  ".join(f"N={n}: {p:.0%}" for n, p in zip(g.n_personen, g.power)))

    zeichne(tab, r, endung)
    print(f"\nGespeichert: ergebnisse/10_power_analyse{endung}.png, ergebnisse/power_analyse{endung}.csv")


# ---------------------------------------------------------------------------
# 4) Grafik
# ---------------------------------------------------------------------------
def zeichne(tab, r, endung=""):
    """Drei Felder: Präzision für beta_nachbarn, Präzision für die Game-Verschiebung
    (je eine Linie pro Vignettenzahl), Power in der konservativen Welt."""
    # V ist eine geordnete Größe -> eine Farbe, von hell nach dunkel (sequenziell)
    blau = {1: "#9cc3f0", 2: "#5d9fe8", 3: "#257de0", 5: "#0f4c99"}
    orange, grau = "#f47230", "#666666"
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), sharey=True)
    titel = {"beta_nachbarn": "β Nachbarn (sozialer Einfluss)",
             "game_verschiebung": "Game-Verschiebung (Absicht → Verhalten)"}
    basis = tab[tab.welt == "wie simuliert"]
    for ax, par in zip(axes[:2], ["beta_nachbarn", "game_verschiebung"]):
        for v, g in basis[basis.parameter == par].groupby("vignetten"):
            ax.plot(g.n_personen, g.praezision_20 * 100, marker="o", ms=6, lw=2,
                    color=blau[v], label=f"{v} Vignette{'n' if v > 1 else ''} pro Person")
        wahr = basis[basis.parameter == par].wahr.iloc[0]
        ax.set_title(f"{titel[par]}\nwahrer Wert {wahr:g}: Schätzung innerhalb ±20 %",
                     fontsize=10.5, loc="left")
    axes[0].legend(frameon=False, fontsize=9, loc="lower right")

    kons = tab[tab.welt.str.startswith("konservativ")]
    for par, farbe in [("beta_nachbarn", blau[3]), ("game_verschiebung", orange)]:
        g = kons[kons.parameter == par]
        ax = axes[2]
        ax.plot(g.n_personen, g.power * 100, marker="o", ms=6, lw=2, color=farbe,
                label=f"{titel[par].split(' (')[0]} = {g.wahr.iloc[0]:g}")
    axes[2].set_title("Konservativ: beide Effekte halbiert, 3 Vignetten\nPower (95-%-KI schließt 0 aus)",
                      fontsize=10.5, loc="left")
    axes[2].legend(frameon=False, fontsize=9, loc="lower right")

    for ax in axes:
        ax.set_xscale("log")
        ax.set_xticks([100, 200, 400, 800, 1600], ["100", "200", "400", "800", "1600"])
        ax.minorticks_off()
        ax.axhline(ZIEL_ANTEIL * 100, color=grau, lw=1, ls="--")
        ax.set_xlabel("Befragte (N, log-Skala)")
        ax.set_ylim(0, 102)
        ax.grid(alpha=.25, lw=.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("Anteil der Simulationsläufe (%)\n(gestrichelt: Ziel 80 %)")
    fig.suptitle(f"Simulationsbasierte Power-Analyse ({r} Läufe pro Punkt) – "
                 "SIMULIERTE DATEN, Planungsgrundlage unter Annahmen",
                 fontsize=11.5, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(ERG / f"10_power_analyse{endung}.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
