"""
SCHRITT 2 – Auswertung: von den Rohdaten zu Modellparametern
============================================================
(Alle Daten sind simuliert, siehe 01_survey_simulieren.py.)

  2a) Skalen, Reliabilität (Alpha, Omega aus der CFA), konfirmatorische Faktorenanalyse
      (semopy), Messinvarianz nach Altersgruppe, HTMT, Skalen-Korrelationen,
      PMT-Indizes Bedrohung und Bewältigung aus Faktorwerten (skalen.py)
  2b) Entscheidungsmodell: diskretes Hazardmodell (cloglog) mit Random Intercept,
      Survey-Intervalle UND Spielstunden in einem Modell (Dummy "game")
        handeln ~ log_stunde + nachbarn + warnkanal + umwelt
                  + warnung × beachten + bedrohung * bewaeltigung + furcht + vertrauen
                  + Bedarf + Förderer/Hindernisse + Gesamtreaktion + Vignetten-Reihenfolge
                  + game + (1 | person)
  2c) Welches Ziel? Multinomiales Logit mit Verfügbarkeit (tanken nur mit Auto), eigener
      ML-Schätzer, Standardfehler nach Person geclustert
  2d) Welche Reaktion? Multinomiales Logit adaptiv / informieren / abwarten / maladaptiv
      (wird zuerst geschätzt, weil das Hazardmodell die Reaktion als Kovariate nutzt)
  2e) PADM-Kette: Empfang je Kanal, Beachten, Verstehen, Informationsquellen
  2f) Vergleich geschätzt vs. wahr (Parameter Recovery) mit 95-%-Intervallen, auch für die
      Zielwahl. Recovery = Verifikation des Schätzers, keine Validierung des Modells.

Erzeugt:
  daten/personen_skalen.csv  – Personen mit Skalenwerten (Basis der synthetischen Bevölkerung)
  daten/parameter.json       – geschätzte Parameter für das agentenbasierte Modell
  ergebnisse/01_survey_anteile.png, 15_skalen_korrelation.png, 16_parameter_recovery.png,
             cfa_ladungen.csv, htmt.csv, messinvarianz_alter.csv, skalen_reliabilitaet.csv,
             parameter_recovery.csv

Option:
  --spiel-logs [ORDNER]  liest zusätzlich echte Logs aus dem Spiel ein (Standard: game/logs)
                         und verknüpft sie per Teilnahmecode mit dem Survey-Export
  --survey-export PFAD   Survey-Export für die Verknüpfung (Standard: personen_echt*.csv
                         im Log-Ordner, sonst survey/export/personen_echt.csv)
  --nur-echt             wertet NUR echte Befragte aus (survey/export/personen_echt.csv,
                         survey_long_echt.csv, survey_vignetten_echt.csv; geschrieben von
                         survey/export_sosci.py). Keine Recovery (wahre Werte unbekannt).
                         Spiel-Logs nur zusätzlich mit --spiel-logs.
"""
import json
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
import semopy                 # konfirmatorische Faktorenanalyse (seit Review 2)
import statsmodels.formula.api as smf
from scipy import optimize, stats

import hazard_modell as hz
from skalen import SKALEN_2, SKALEN_3, item_spalten, skalen_bilden, skalenname

warnings.filterwarnings("ignore")
ORDNER = Path(__file__).parent
DATEN, ERG = ORDNER / "daten", ORDNER / "ergebnisse"
ERG.mkdir(exist_ok=True)

NUR_ECHT = "--nur-echt" in sys.argv
if NUR_ECHT:
    # Nur echte Befragte (Format wie daten/*.csv, person ab 1.000.000)
    EXPORT = ORDNER / "survey" / "export"
    personen = pd.read_csv(EXPORT / "personen_echt.csv")
    survey = pd.read_csv(EXPORT / "survey_long_echt.csv", keep_default_na=False)
    vignetten = pd.read_csv(EXPORT / "survey_vignetten_echt.csv", keep_default_na=False)
    game = pd.read_csv(DATEN / "game_long.csv", keep_default_na=False).iloc[:0]   # leer, gleiche Spalten
    wahr = None                       # bei echten Daten unbekannt -> keine Recovery
    print(f"--nur-echt: {len(personen)} echte Befragte aus {EXPORT}")
else:
    personen = pd.read_csv(DATEN / "personen.csv")
    survey = pd.read_csv(DATEN / "survey_long.csv", keep_default_na=False)
    vignetten = pd.read_csv(DATEN / "survey_vignetten.csv", keep_default_na=False)
    game = pd.read_csv(DATEN / "game_long.csv", keep_default_na=False)
    wahr = json.loads((DATEN / "wahre_parameter.json").read_text())


def REFERENZ_MASKE(df):
    """Zeilen, aus denen das Messmodell geschätzt wird: die Stichprobe dieses Laufs
    (simuliert bzw. mit --nur-echt die echten Befragten), nicht angehängte Spiel-Personen."""
    return np.ones(len(df), bool) if NUR_ECHT else (df["person"] < 1_000_000).to_numpy()

# --- Optional: echte Spiel-Logs aus dem PyGame-Prototyp (game/spiel.py) -------
# Ablauf der echten Erhebung ("Online-Survey + Serious Game"):
#   1. Teilnehmende füllen den SoSci-Fragebogen aus und bekommen dort einen Teilnahmecode.
#   2. Im Spiel geben sie diesen Code ein; das Spiel schreibt je Sitzung
#      sitzung_*_code.csv (Spalten person, teilnahmecode) und sitzung_*_game_long.csv.
#   3. Hier werden beide über den Code verknüpft: Die Personenmerkmale kommen aus dem
#      Survey-Export (personen_echt.csv: Format von personen.csv, person ab 1.000.000,
#      letzte Spalte teilnahmecode), die Entscheidungen aus dem Spiel-Log.
# Wo liegt der Survey-Export? --survey-export PFAD, sonst personen_echt*.csv im
# Log-Ordner (Testdaten), sonst survey/export/personen_echt.csv.
# Ohne Survey-Export gilt der alte Weg (Kurzfragebogen im Spiel, sitzung_*_personen.csv).


JA_NEIN = ("medikamente", "heizung_ohne_strom", "mobil_eingeschraenkt", "bus", "pflege",
           "strom_geraet", "medikamente_kuehl")


def _ist_ja_nein(spalte):
    return (spalte.startswith(("kanal_", "info_")) and not spalte.startswith("info_suche")
            or spalte in JA_NEIN)


def _nicht_erhoben_auffuellen(neu, spalten, quelle):
    """Ja/Nein-Merkmale, die eine Quelle GAR NICHT erhoben hat (Spalte fehlt oder ist ganz
    leer, z. B. ältere Spielversionen), als 0 setzen – mit Meldung. Einzelne fehlende
    Antworten (SoSci-Code "keine Angabe" -> NaN) bleiben dagegen NaN: das ist keine 0,
    sondern unbekannt. Fehlende Skalen bleiben immer leer."""
    neu = neu.copy()
    gesetzt = []
    for spalte in spalten:
        if spalte not in neu or neu[spalte].isna().all():
            if _ist_ja_nein(spalte):
                neu[spalte] = 0
                gesetzt.append(spalte)
            elif spalte not in neu:
                neu[spalte] = np.nan
    if gesetzt:
        print(f"   Hinweis ({quelle}): {len(gesetzt)} Ja/Nein-Merkmale nicht erhoben, als 0 gesetzt: "
              + ", ".join(gesetzt[:8]) + (" …" if len(gesetzt) > 8 else ""))
    return neu[spalten]


def _fehlende_melden(df, quelle):
    """Überblick über fehlende Werte (echte Survey-Daten: "keine Angabe", Abbruch)."""
    fehl = df.drop(columns=["person", "teilnahmecode"], errors="ignore").isna().sum()
    fehl = fehl[fehl > 0].sort_values(ascending=False)
    if len(fehl) == 0:
        print(f"   {quelle}: keine fehlenden Werte")
        return
    n_pers = df.drop(columns=["teilnahmecode"], errors="ignore").isna().any(axis=1).sum()
    print(f"   {quelle}: {n_pers} von {len(df)} Personen mit mindestens einem fehlenden Wert; "
          f"am häufigsten: " + ", ".join(f"{k} ({v})" for k, v in fehl.head(6).items()))
    print("   Skalen gelten, wenn mindestens 2 von 3 Items beantwortet sind; wer danach in einem"
          " Modellprädiktor fehlt, wird im jeweiligen Modell ausgelassen (Meldung dort).")


def _code(x):
    """Teilnahmecode vereinheitlichen (Leerzeichen weg, Großbuchstaben)."""
    return x.astype(str).str.strip().str.upper()


if "--spiel-logs" in sys.argv:
    i = sys.argv.index("--spiel-logs")
    log_ordner = (Path(sys.argv[i + 1]) if len(sys.argv) > i + 1 and not sys.argv[i + 1].startswith("-")
                  else ORDNER / "game" / "logs")
    if "--survey-export" in sys.argv:
        export = Path(sys.argv[sys.argv.index("--survey-export") + 1])
    else:
        kandidaten = sorted(log_ordner.glob("personen_echt*.csv"))
        export = kandidaten[0] if kandidaten else ORDNER / "survey" / "export" / "personen_echt.csv"
    sitzungen = sorted(log_ordner.glob("sitzung_*_game_long.csv"))
    spalten = personen.columns

    if export.exists():
        # ---- Weg 1: Survey und Spiel über den Teilnahmecode koppeln ----------------
        echt = pd.read_csv(export)
        echt["teilnahmecode"] = _code(echt["teilnahmecode"])
        _fehlende_melden(echt, "Survey-Export")
        # Codes, die im Export mehrfach vorkommen, sind nicht eindeutig -> nicht verknüpfen
        doppelt_export = set(echt.loc[echt["teilnahmecode"].duplicated(keep=False), "teilnahmecode"])
        code_zu_person = dict(zip(echt["teilnahmecode"], echt["person"]))
        # Erst alle Sitzungen einlesen, damit ein Code, der in mehreren Sitzungen benutzt
        # wurde, erkannt wird (eine Person darf nur EIN Spiel-Log beitragen)
        kandidaten = []
        for g in sitzungen:
            c = Path(str(g).replace("_game_long", "_code"))
            log = pd.read_csv(g, keep_default_na=False)
            code = _code(pd.read_csv(c, dtype=str)["teilnahmecode"]).iloc[0] if c.exists() else None
            kandidaten.append((g, log, code))
        haeufig = pd.Series([k for _, _, k in kandidaten if k]).value_counts()
        verknuepft, ohne, doppelt, logs, ids = 0, 0, 0, [], []
        for g, log, code in kandidaten:
            if len(log) == 0:
                continue                                   # Spiel abgebrochen, keine Entscheidung
            if code is None or code not in code_zu_person:
                ohne += 1
                continue
            if code in doppelt_export or haeufig[code] > 1:
                doppelt += 1
                continue
            log["person"] = code_zu_person[code]           # Spiel-ID -> Survey-ID
            logs.append(log)
            ids.append(code_zu_person[code])
            verknuepft += 1
        if logs:
            # Nur die Survey-Personen anhängen, die auch gespielt haben; Spalten wie personen.csv
            neu = _nicht_erhoben_auffuellen(echt[echt["person"].isin(ids)], spalten, "Survey-Export")
            personen = pd.concat([personen, neu], ignore_index=True)
            game = pd.concat([game] + logs, ignore_index=True)
        print(f"Survey-Export {export}: {len(echt)} Personen")
        print(f"{verknuepft} Spiel-Sitzungen mit Survey verknüpft, {ohne + doppelt} ohne Treffer "
              f"(davon {doppelt} mit doppeltem Code)")
    else:
        # ---- Weg 2 (alt): Personenmerkmale aus dem Kurzfragebogen im Spiel ----------
        paare = [(Path(str(g).replace("_game_long", "_personen")), g) for g in sitzungen]
        paare = [(p, g) for p, g in paare if p.exists() and len(pd.read_csv(g)) > 0]
        if paare:
            neu = pd.concat([pd.read_csv(p) for p, _ in paare], ignore_index=True)
            neu = _nicht_erhoben_auffuellen(neu, spalten, "Kurzfragebogen im Spiel")
            personen = pd.concat([personen, neu], ignore_index=True)
            game = pd.concat([game] + [pd.read_csv(g, keep_default_na=False) for _, g in paare],
                             ignore_index=True)
        print(f"Kein Survey-Export gefunden ({export}). Echte Spiel-Logs aus {log_ordner}: "
              f"{len(paare)} Sitzungen mit Kurzfragebogen übernommen")


# =============================================================================
# 2a) Skalen, Reliabilität, CFA, Messinvarianz, HTMT, PMT-Indizes
# =============================================================================
def cronbach_alpha(df):
    """Alpha = k/(k−1) · (1 − Σ Item-Varianzen / Varianz der Summe).
    Untergrenze der Reliabilität, wenn alle Items gleich stark laden (tau-äquivalent)."""
    df = df.dropna()
    k = df.shape[1]
    return k / (k - 1) * (1 - df.var(ddof=1).sum() / df.sum(1).var(ddof=1))


print("2a) Skalen und Reliabilität (Theorie: PMT = Rogers 1975/1983, PADM = Lindell & Perry 2012)")
# Messmodell (Faktorwerte) nur aus den Referenzzeilen schätzen: simulierte Stichprobe bzw.
# mit --nur-echt die echten Befragten. Angehängte Spiel-Personen verschieben es nicht.
personen = skalen_bilden(personen, referenz=REFERENZ_MASKE(personen))
THEORIE = {"schwere": "PMT Bedrohung", "verwund": "PMT Bedrohung", "belohn": "PMT Bedrohung (−)",
           "wirks": "PMT Bewältigung", "selbstw": "PMT Bewältigung", "kosten": "PMT Bewältigung (−)",
           "furcht": "PMT Mediator", "beachten": "PADM Beachten", "verstehen": "PADM Verstehen",
           "info_suche": "PADM Infosuche",
           "vertrauen_behoerden": "PADM Akteure", "vertrauen_hilfsorg": "PADM Akteure",
           "vertrauen_medien": "PADM Akteure"}
SKALEN = [s for s in SKALEN_3 + SKALEN_2 if all(c in personen for c in item_spalten(s))]

# --- Konfirmatorische Faktorenanalyse (CFA) aller Mehr-Item-Skalen mit semopy ----------
# Jedes Item lädt nur auf seinen Faktor; alle Faktoren dürfen korrelieren. Schätzung:
# Maximum Likelihood auf Pearson-Kovarianzen (Likert-Items als metrisch behandelt; die
# ordinale Variante mit polychorischen Korrelationen, WLSMV, steht im lavaan-Skript des
# Methodik-Threads). Gütekriterien (Faustregeln, Hu & Bentler 1999 – Quelle vor
# Veröffentlichung prüfen): CFI ≥ 0,95, RMSEA ≤ 0,06, SRMR ≤ 0,08.
def cfa_beschreibung(skalen, ladungen=None):
    """lavaan/semopy-Syntax. ladungen: dict item -> fester Wert (für die metrische Invarianz)."""
    zeilen = []
    for s in skalen:
        teile = [(f"{ladungen[c]:.6f}*{c}" if ladungen else c) for c in item_spalten(s)]
        # Faktornamen mit "F_", weil das erste Infosuche-Item "info_suche" heißt wie die Skala
        zeilen.append(f"F_{s} =~ " + " + ".join(teile))
    return "\n".join(zeilen)


def srmr(modell, daten):
    """Standardized Root Mean Square Residual: mittlere Abweichung zwischen beobachteten und
    vom Modell vorhergesagten Korrelationen."""
    S = modell.mx_cov
    Sigma = modell.calc_sigma()[0]
    d = np.sqrt(np.diag(S))
    R_s, R_m = S / np.outer(d, d), Sigma / np.outer(d, d)
    iu = np.tril_indices_from(S)
    return float(np.sqrt(np.mean((R_s - R_m)[iu] ** 2)))


def cfa_fit(skalen, daten, ladungen=None):
    m = semopy.Model(cfa_beschreibung(skalen, ladungen))
    m.fit(daten)
    st = semopy.calc_stats(m).T["Value"]
    return m, {"chi2": float(st["chi2"]), "df": float(st["DoF"]), "CFI": float(st["CFI"]),
               "TLI": float(st["TLI"]), "RMSEA": float(st["RMSEA"]), "SRMR": srmr(m, daten)}


items_alle = [c for s in SKALEN for c in item_spalten(s)]
cfa_daten = personen.loc[REFERENZ_MASKE(personen), items_alle].dropna()
cfa_modell, cfa_guete = cfa_fit(SKALEN, cfa_daten)
cfa_tab = cfa_modell.inspect(std_est=True)
cfa_lad = cfa_tab[(cfa_tab["op"] == "~") & cfa_tab["lval"].isin(items_alle)][["rval", "lval", "Estimate", "Est. Std"]]
cfa_lad.columns = ["faktor", "item", "ladung_roh", "ladung_std"]
cfa_lad["faktor"] = cfa_lad["faktor"].str.replace("F_", "", n=1, regex=False)
cfa_lad.to_csv(ERG / "cfa_ladungen.csv", index=False)
print(f"   CFA ({len(SKALEN)} Faktoren, {len(items_alle)} Items, N = {len(cfa_daten)}): "
      + ", ".join(f"{k} = {v:.3f}" if k not in ("chi2", "df") else f"{k} = {v:.0f}" for k, v in cfa_guete.items()))

# Reliabilität: Alpha (setzt gleiche Ladungen voraus) und Omega aus der CFA
# (ω = (Σλ)² / ((Σλ)² + Σθ) mit standardisierten Ladungen λ, θ = 1 − λ²; erlaubt
# unterschiedliche Ladungen). Bei kongenerischen Items ist Alpha etwas kleiner als Omega.
rel = []
for s in SKALEN:
    cols = item_spalten(s)
    lam = cfa_lad.set_index("item").loc[cols, "ladung_std"].to_numpy(float)
    omega = lam.sum() ** 2 / (lam.sum() ** 2 + (1 - lam ** 2).sum())
    rel.append({"skala": s, "theorie": THEORIE[s], "items": len(cols),
                "mittelwert": personen[skalenname(s)].mean(),
                "alpha": cronbach_alpha(personen[cols]), "omega": omega,
                "n_vollstaendig": int(personen[cols].notna().all(axis=1).sum()),
                "n_skalenwert": int(personen[skalenname(s)].notna().sum())})
rel = pd.DataFrame(rel)
print(rel.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
print("   Omega aus der CFA (standardisierte Ladungen); bei Zweier-Skalen sind beide Ladungen")
print("   nur über die Korrelation mit den anderen Faktoren bestimmt.")
rel.to_csv(ERG / "skalen_reliabilitaet.csv", index=False)

# --- HTMT (Heterotrait-Monotrait-Verhältnis): Trennschärfe zwischen Konstrukten --------
# HTMT_ij = mittlere Korrelation zwischen Items von i und j, geteilt durch die Wurzel aus
# dem Produkt der mittleren Korrelationen innerhalb von i und innerhalb von j.
# Werte über 0,85 deuten darauf, dass zwei Skalen kaum Verschiedenes messen
# (Henseler, Ringle & Sarstedt 2015 – Quelle vor Veröffentlichung prüfen).
rk_items = cfa_daten.corr().abs()
def _mono(s):
    c = item_spalten(s)
    sub = rk_items.loc[c, c].to_numpy()
    return sub[np.triu_indices(len(c), 1)].mean()
htmt = pd.DataFrame(index=SKALEN, columns=SKALEN, dtype=float)
for i, a in enumerate(SKALEN):
    for b_ in SKALEN[i + 1:]:
        hetero = rk_items.loc[item_spalten(a), item_spalten(b_)].to_numpy().mean()
        htmt.loc[a, b_] = htmt.loc[b_, a] = hetero / np.sqrt(_mono(a) * _mono(b_))
htmt.to_csv(ERG / "htmt.csv")
hoch = [(a, b_, htmt.loc[a, b_]) for i, a in enumerate(SKALEN) for b_ in SKALEN[i + 1:] if htmt.loc[a, b_] > 0.85]
print(f"   HTMT: höchster Wert {np.nanmax(htmt.to_numpy()):.2f}; über 0,85: "
      + (", ".join(f"{a}–{b_} ({v:.2f})" for a, b_, v in hoch) if hoch else "keine"))

# --- Messinvarianz nach Altersgruppe (unter 60 / ab 60) für die PMT-Skalen ---------------
# Frage: Messen die Items in beiden Gruppen dasselbe? Sonst wären Gruppenvergleiche (z. B.
# "Ältere sehen die Lage bedrohlicher") nicht interpretierbar.
#   konfigural: gleiche Struktur, alles frei je Gruppe
#   metrisch:   zusätzlich gleiche Ladungen. Hier zweistufig angenähert: Ladungen aus der
#               Gesamtstichprobe, in jeder Gruppe fest (Faktorvarianzen frei). Das ist
#               etwas strenger als die gemeinsame ML-Schätzung (konservativ).
#   skalar (gleiche Intercepts) braucht ein Modell mit Mittelwerten -> lavaan-Skript.
# Entscheidung: ΔCFI ≤ 0,01 spricht für Invarianz (Cheung & Rensvold 2002 – Quelle vor
# Veröffentlichung prüfen).
PMT_SKALEN = ["schwere", "verwund", "belohn", "wirks", "selbstw", "kosten", "furcht"]
mi_daten = personen.loc[REFERENZ_MASKE(personen)].dropna(subset=[c for s in PMT_SKALEN for c in item_spalten(s)])
gruppe = (mi_daten["alter"] >= 60).to_numpy()
inv = []
if gruppe.sum() >= 100 and (~gruppe).sum() >= 100:
    gesamt, _ = cfa_fit(PMT_SKALEN, mi_daten)
    g_tab = gesamt.inspect()
    fest = {r.lval: float(r.Estimate) for r in g_tab[g_tab.op == "~"].itertuples()}
    for stufe, lad in [("konfigural", None), ("metrisch", fest)]:
        teile = [cfa_fit(PMT_SKALEN, mi_daten[g], lad)[1] for g in (~gruppe, gruppe)]
        chi2 = sum(t["chi2"] for t in teile)
        df_ = sum(t["df"] for t in teile)
        inv.append({"stufe": stufe, "chi2": chi2, "df": df_,
                    "CFI_mittel": np.mean([t["CFI"] for t in teile]),
                    "RMSEA_mittel": np.mean([t["RMSEA"] for t in teile])})
    inv = pd.DataFrame(inv)
    inv["delta_chi2"] = inv["chi2"].diff()
    inv["delta_df"] = inv["df"].diff()
    inv["delta_CFI"] = inv["CFI_mittel"].diff()
    inv["p_delta"] = [np.nan] + [float(stats.chi2.sf(inv.delta_chi2[1], inv.delta_df[1]))]
    inv.to_csv(ERG / "messinvarianz_alter.csv", index=False)
    print(f"   Messinvarianz Alter <60 / ≥60 (PMT-Skalen, n = {(~gruppe).sum()} / {gruppe.sum()}): "
          f"ΔCFI metrisch = {inv.delta_CFI[1]:+.3f}, Δχ² = {inv.delta_chi2[1]:.1f} "
          f"(df {inv.delta_df[1]:.0f}, p = {inv.p_delta[1]:.2f})")
else:
    print("   Messinvarianz: zu wenige Personen je Altersgruppe (mindestens 100 nötig)")

# Korrelationsmatrix der Skalenwerte als Grafik
reihen = [skalenname(s) for s in SKALEN] + ["bedrohung", "bewaeltigung"]
korr = personen[reihen].corr()
fig, ax = plt.subplots(figsize=(9.5, 8))
im = ax.imshow(korr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(reihen)), reihen, rotation=60, ha="right")
ax.set_yticks(range(len(reihen)), reihen)
for i in range(len(reihen)):
    for j in range(len(reihen)):
        ax.text(j, i, f"{korr.iloc[i, j]:.2f}".replace("0.", ".").replace("1.00", "1"),
                ha="center", va="center", fontsize=7,
                color="white" if abs(korr.iloc[i, j]) > 0.6 else "black")
fig.colorbar(im, ax=ax, shrink=0.8, label="Korrelation (Pearson)")
ax.set_title("Skalen-Korrelationen: PMT- und PADM-Konstrukte\n"
             f"(CFA: CFI {cfa_guete['CFI']:.3f}, RMSEA {cfa_guete['RMSEA']:.3f}, SRMR {cfa_guete['SRMR']:.3f})")
fig.text(0.01, 0.01, "Simulierte Daten · Lern- und Demonstrationsmodell", fontsize=8, color="gray")
fig.tight_layout()
fig.savefig(ERG / "15_skalen_korrelation.png", dpi=150)
plt.close(fig)

print("\n   PMT-Indizes (skalen.py): aus Regressions-Faktorwerten, SD des latenten Index = 1.")
print("   Faktorwerte gleichen die Abschwächung durch Messfehler weitgehend aus.")
print(f"   Korrelation Bedrohung–Bewältigung: {personen['bedrohung'].corr(personen['bewaeltigung']):.2f}")
personen.to_csv(DATEN / "personen_skalen.csv", index=False)

# =============================================================================
# 2d) (zuerst) Multinomiales Logit: welche Reaktion? (PMT: adaptiv vs. maladaptiv)
#     Kommt vor dem Hazardmodell, weil das Hazardmodell die Reaktion als Kovariate nutzt.
# =============================================================================
print("\n2d) Gesamtreaktion: multinomiales Logit (Referenz adaptiv), Standardfehler nach Person geclustert")
REAKTIONEN = ["adaptiv", "informieren", "abwarten", "maladaptiv"]
REAKTION_PERSON = ["bedrohung", "bewaeltigung", "bedrohung_x_bewaeltigung", "furcht_c",
                   "vertrauen_behoerden_c", "info_suche_c", "vertrauen_medien_c", "verantwortung_behoerden_c"]
REAKTION_X = REAKTION_PERSON + ["warnung", "umwelt", "nachbarn"]
rk = vignetten.merge(personen[["person"] + REAKTION_PERSON], on="person").dropna(subset=REAKTION_X)
print("   Anteile:", rk["reaktion"].value_counts(normalize=True).round(3).to_dict())
rk["reaktion_nr"] = rk["reaktion"].map({r: i for i, r in enumerate(REAKTIONEN)})
mr = smf.mnlogit("reaktion_nr ~ " + " + ".join(REAKTION_X), rk).fit(
    disp=False, maxiter=300, cov_type="cluster", cov_kwds={"groups": rk["person"].to_numpy()})
reaktion_param = {r: dict(mr.params[i].items()) for i, r in enumerate(REAKTIONEN[1:])}
reaktion_se = {r: dict(mr.bse[i].items()) for i, r in enumerate(REAKTIONEN[1:])}
mal = rk[rk.reaktion == "maladaptiv"]
horten_anteil = float((mal["reaktion_detail"] == "horten").mean()) if len(mal) else 0.5
print(f"   davon maladaptiv: horten {horten_anteil:.0%}, verdrängen {1 - horten_anteil:.0%}")


def reaktion_wahrscheinlichkeiten(df):
    """P(adaptiv, informieren, abwarten, horten, verdrängen) aus dem geschätzten Modell –
    für Spiel-Logs ohne Reaktionsfrage (Erwartungswert statt beobachteter Reaktion)."""
    u = [np.zeros(len(df))]
    for r in REAKTIONEN[1:]:
        u.append(reaktion_param[r]["Intercept"] + sum(reaktion_param[r][k] * df[k].to_numpy(float)
                                                      for k in REAKTION_X))
    u = np.vstack(u).T
    w = np.exp(u - u.max(1, keepdims=True))
    w /= w.sum(1, keepdims=True)
    return {"informieren": w[:, 1], "abwarten": w[:, 2],
            "horten": w[:, 3] * horten_anteil, "verdraengen": w[:, 3] * (1 - horten_anteil)}


# =============================================================================
# 2b) Diskretes Hazardmodell (Survey-Intervalle + Spielstunden)
# =============================================================================
PERSON_MERKMALE = ["bedrohung", "bewaeltigung", "bedrohung_x_bewaeltigung", "furcht_c",
                   "vertrauen_behoerden_c", "vorrat_tage", "kinder", "mobil_eingeschraenkt",
                   "pflege", "strom_geraet"]
SITUATION = ["nachbarn", "warnkanal_app", "warnkanal_sirene", "warnkanal_nachbar",
             "warnung_x_beachten", "umwelt"]
REAKTION_DUMMIES = ["reaktion_informieren", "reaktion_abwarten", "reaktion_horten", "reaktion_verdraengen"]
REIHENFOLGE = ["slot_2", "slot_3"]
PRAEDIKTOREN = ["Intercept"] + SITUATION + PERSON_MERKMALE + REAKTION_DUMMIES + REIHENFOLGE + ["game"]


def reaktion_dummies(df):
    """Aus reaktion/reaktion_detail die vier Dummies (Referenz adaptiv)."""
    r, d = df["reaktion"].astype(str), df["reaktion_detail"].astype(str)
    return pd.DataFrame({"reaktion_informieren": (r == "informieren").astype(float),
                         "reaktion_abwarten": (r == "abwarten").astype(float),
                         "reaktion_horten": ((r == "maladaptiv") & (d == "horten")).astype(float),
                         "reaktion_verdraengen": ((r == "maladaptiv") & (d != "horten")).astype(float)},
                        index=df.index)


# Survey: Risiko-Set. Es zählt jede Vignette bis einschließlich zum ersten Intervall mit
# "ja". Die späteren Antworten gehen in die Zielwahl (2c) ein.
survey = survey.sort_values(["person", "vignette", "stunde"])
schon = survey.groupby(["person", "vignette"]).handeln.cumsum() - survey.handeln
risiko = survey[schon == 0].copy()
risiko = risiko.merge(vignetten[["person", "vignette", "reaktion", "reaktion_detail"]],
                      on=["person", "vignette"], how="left")
risiko["von"] = risiko["stunde"] - risiko["intervall_h"]
risiko["bis"] = risiko["stunde"]
risiko["game"] = 0
for k in ("app", "sirene", "nachbar"):
    risiko[f"warnkanal_{k}"] = (risiko["warnkanal"] == k).astype(int)
risiko[REAKTION_DUMMIES] = reaktion_dummies(risiko)
risiko.loc[risiko["reaktion"].isna() | (risiko["reaktion"] == ""), REAKTION_DUMMIES] = np.nan
for s in (2, 3):
    risiko[f"slot_{s}"] = (risiko["slot"] == s).astype(int)

# Spiel: eine Zeile pro Stunde; die Spielwarnung ist eine Textwarnung (wie "app").
spiel = game.copy()
spiel["von"], spiel["bis"], spiel["game"] = spiel["stunde"] - 1, spiel["stunde"], 1
if "warnkanal" not in spiel:
    spiel["warnkanal"] = np.where(spiel["warnung"] == 1, "app", "keine")
if "umwelt" not in spiel:
    spiel["umwelt"] = 0
for k in ("app", "sirene", "nachbar"):
    spiel[f"warnkanal_{k}"] = (spiel["warnkanal"] == k).astype(int)
spiel["slot_2"] = spiel["slot_3"] = 0
if len(spiel):
    if "reaktion" not in spiel:
        spiel["reaktion"] = ""
    if "reaktion_detail" not in spiel:
        spiel["reaktion_detail"] = ""
    spiel[REAKTION_DUMMIES] = reaktion_dummies(spiel)
    # Spiel-Logs ohne Reaktionsfrage (ältere Spielversion): Erwartungswert aus dem
    # Reaktionsmodell zur Warnstunde (Warnung ja, Umweltreiz nein, 12/96 Nachbarn)
    ohne = spiel["reaktion"].astype(str).isin(["", "nan"])
    if ohne.any():
        lage = spiel.loc[ohne, ["person"]].merge(personen[["person"] + REAKTION_PERSON], on="person", how="left")
        lage["warnung"], lage["umwelt"], lage["nachbarn"] = 1.0, 0.0, 12 / 96
        pr = reaktion_wahrscheinlichkeiten(lage.fillna(0))
        for r, w in pr.items():
            spiel.loc[ohne, f"reaktion_{r}"] = w
        print(f"   Hinweis: {spiel.loc[ohne, 'person'].nunique()} Spiel-Personen ohne Reaktionsfrage -> "
              "Reaktion als Erwartungswert aus dem Reaktionsmodell")
else:
    for c in REAKTION_DUMMIES:
        spiel[c] = []

spalten = ["person", "handeln", "von", "bis"] + [s for s in SITUATION if s != "warnung_x_beachten"] \
    + REAKTION_DUMMIES + REIHENFOLGE + ["game"]
beide = pd.concat([risiko[spalten], spiel[spalten]], ignore_index=True)
beide = beide.merge(personen[["person", "beachten_c"] + PERSON_MERKMALE], on="person")
# PADM Beachten: Die Warnung wirkt stärker, je mehr man Warnungen beachtet
warn = beide[["warnkanal_app", "warnkanal_sirene", "warnkanal_nachbar"]].sum(1) > 0
beide["warnung_x_beachten"] = warn * beide["beachten_c"]
beide = beide.drop(columns="beachten_c")
vorher, pers_vorher = len(beide), beide["person"].nunique()
unvollst = beide[PERSON_MERKMALE + ["warnung_x_beachten"]].isna().any(axis=1)
if unvollst.any():
    raus = beide.loc[unvollst, "person"].unique()
    ursachen = beide.loc[unvollst].drop_duplicates("person")[PERSON_MERKMALE].isna().sum()
    ursachen = ursachen[ursachen > 0].sort_values(ascending=False)
    print(f"   Hinweis: {len(raus)} von {pers_vorher} Personen ({unvollst.sum()} Zeilen) fehlen im "
          f"Hazardmodell, davon {(raus >= 1_000_000).sum()} aus dem Survey-Export; fehlend: "
          + ", ".join(f"{k} ({v})" for k, v in ursachen.items()))
beide = beide.dropna()
if len(beide) < vorher and not unvollst.any():
    print(f"   Hinweis: {vorher - len(beide)} Zeilen mit fehlender Situationsangabe ausgelassen")
beide["Intercept"] = 1.0
praed = [p for p in PRAEDIKTOREN if p != "game" or beide["game"].nunique() > 1]

print(f"\n2b) Diskretes Hazardmodell (cloglog, Random Intercept, Gauß-Hermite) – "
      f"{(beide.game == 0).sum()} Survey-Intervalle + {(beide.game == 1).sum()} Spielstunden ...")
d = hz.Daten(beide[praed].to_numpy(), beide["handeln"], beide["von"], beide["bis"],
             beide["person"], praed)
fit = hz.schaetzen(d)
print(f"   konvergiert: {fit['konvergiert']}")
schaetz = dict(zip(fit["namen"], fit["theta"]))
se = dict(zip(fit["namen"], fit["se"]))
game_versch = float(schaetz.pop("game", np.nan))
sd_person = float(np.exp(schaetz.pop("log_sigma")))
beta = {k: float(schaetz[k]) for k in ["Intercept", "log_stunde"] + SITUATION + PERSON_MERKMALE
        + REAKTION_DUMMIES + REIHENFOLGE}
print(f"   Reaktion -> Rate (Referenz adaptiv): "
      + ", ".join(f"{k.replace('reaktion_', '')} {beta[k]:+.2f}" for k in REAKTION_DUMMIES))
print(f"   Reihenfolge der Vignette: slot_2 {beta['slot_2']:+.2f} (SE {se['slot_2']:.2f}), "
      f"slot_3 {beta['slot_3']:+.2f} (SE {se['slot_3']:.2f})")

# Grafik: Anteil "würde in diesem Zeitraum losgehen" (alle Antworten) je Intervall
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5))
for nb, g in survey.groupby("nachbarn"):
    anteil = g.groupby("stunde").handeln.mean()
    axs[0].plot(anteil.index, anteil.values * 100, marker="o", label=f"{int(nb*100)} % Nachbarn los")
axs[0].set(xlabel="Ende des Zeitraums (Stunden seit Stromausfall)",
           ylabel="'würde in diesem Zeitraum losgehen' (%)", title="Survey: Rohdaten nach sozialem Hinweisreiz")
for wk, g in survey.groupby("warnkanal"):
    anteil = g.groupby("stunde").handeln.mean()
    axs[1].plot(anteil.index, anteil.values * 100, marker="o", label=f"Warnung: {wk}")
axs[1].set(xlabel="Ende des Zeitraums (Stunden seit Stromausfall)", ylabel="(%)",
           title="Survey: Rohdaten nach Warnkanal (PADM)")
for ax in axs:
    ax.legend(fontsize=8); ax.grid(alpha=.3)
fig.text(0.01, 0.01, "Simulierte Daten · Zeiträume 0–3, 3–12, 12–24, 24–48, 48–72 h unterschiedlich lang",
         fontsize=8, color="gray")
fig.tight_layout()
fig.savefig(ERG / "01_survey_anteile.png", dpi=150)
plt.close(fig)

# =============================================================================
# 2c) Multinomiales Logit: welches Ziel? Mit Verfügbarkeit (tanken nur mit Auto)
# =============================================================================
# statsmodels kann keine Verfügbarkeit: Wer kein Auto hat, kann nicht tanken, und dann
# würde der Auto-Koeffizient beim Tanken gegen unendlich laufen. Darum ein eigener
# Maximum-Likelihood-Schätzer: Für jede Wahl zählen nur die verfügbaren Ziele
#   P(Ziel j) = exp(u_j) / Σ_{k verfügbar} exp(u_k),   u_einkaufen = 0.
# Jedes Ziel hat eigene Merkmale (tanken ohne "auto"). Standardfehler: Sandwich,
# nach Person geclustert (eine Person liefert mehrere Wahlen).
print("\n2c) Multinomiales Logit (welches Ziel?) mit Verfügbarkeit, SE nach Person geclustert")
aktionen = ["einkaufen", "tanken", "apotheke_arzt", "anlaufstelle", "gebiet_verlassen"]
AKTION_X = ["auto", "kinder", "alter_10", "log_stunde", "medikamente", "heizung_ohne_strom",
            "vertrauen_hilfsorg_c", "kosten_c"]
AKTION_SPEZ = {a: ["Intercept"] + [x for x in AKTION_X if not (a == "tanken" and x == "auto")]
               for a in aktionen[1:]}
VERFUEGBARKEIT = {"tanken": "auto"}
akt = pd.concat([survey[survey.handeln == 1], game[game.handeln == 1]], ignore_index=True)
akt = akt[akt["aktion"].isin(aktionen)].merge(
    personen[["person"] + [x for x in AKTION_X if x != "log_stunde"]], on="person").dropna(
    subset=[x for x in AKTION_X if x != "log_stunde"])
akt["log_stunde"] = np.log(akt["stunde"])
akt["Intercept"] = 1.0
print("   Gewählte Ziele (Survey + Spiel, ohne 'anderes'):", akt["aktion"].value_counts().to_dict())


def mnl_schaetzen(df, spez, verfuegbar, ziele, cluster):
    """Multinomiales Logit mit Verfügbarkeit und zielspezifischen Merkmalen."""
    y = df["aktion"].map({a: i for i, a in enumerate(ziele)}).to_numpy()
    Xs = [df[spez[a]].to_numpy(float) for a in ziele[1:]]
    grenzen = np.cumsum([0] + [len(spez[a]) for a in ziele[1:]])
    V = np.ones((len(df), len(ziele)), bool)
    for a, spalte in verfuegbar.items():
        V[:, ziele.index(a)] = df[spalte].to_numpy() == 1
    Y = np.eye(len(ziele))[y]

    def nutzen(theta):
        U = np.zeros((len(df), len(ziele)))
        for j, X in enumerate(Xs):
            U[:, j + 1] = X @ theta[grenzen[j]:grenzen[j + 1]]
        U = np.where(V, U, -np.inf)
        U -= U.max(1, keepdims=True)
        P = np.exp(U)
        return P / P.sum(1, keepdims=True)

    def scores(theta):
        P = nutzen(theta)
        R_ = Y - P                                         # beobachtet − erwartet
        return np.hstack([X * R_[:, [j + 1]] for j, X in enumerate(Xs)])

    def nll(theta):
        P = nutzen(theta)
        return -np.log(np.maximum(P[np.arange(len(df)), y], 1e-300)).sum(), -scores(theta).sum(0)

    k = grenzen[-1]
    erg = optimize.minimize(nll, np.zeros(k), jac=True, method="BFGS", options={"maxiter": 2000})
    theta = erg.x
    # Hesse-Matrix numerisch aus dem analytischen Gradienten, dann Sandwich (Cluster)
    H = np.zeros((k, k))
    for j in range(k):
        e = np.zeros(k); e[j] = 1e-5
        H[:, j] = (nll(theta + e)[1] - nll(theta - e)[1]) / 2e-5
    H = (H + H.T) / 2
    Hinv = np.linalg.pinv(H)
    S = pd.DataFrame(scores(theta)).groupby(np.asarray(cluster)).sum().to_numpy()
    G = len(S)
    vcov = Hinv @ (S.T @ S) @ Hinv * G / max(G - 1, 1)
    se_ = np.sqrt(np.diag(vcov))
    par = {a: dict(zip(spez[a], theta[grenzen[j]:grenzen[j + 1]])) for j, a in enumerate(ziele[1:])}
    sef = {a: dict(zip(spez[a], se_[grenzen[j]:grenzen[j + 1]])) for j, a in enumerate(ziele[1:])}
    return par, sef, bool(erg.success)


aktion_param, aktion_se, ok_mnl = mnl_schaetzen(akt, AKTION_SPEZ, VERFUEGBARKEIT, aktionen, akt["person"])
aktion_param = {a: {k: float(v) for k, v in ks.items()} for a, ks in aktion_param.items()}
print(f"   konvergiert: {ok_mnl}; Tanken-Wahlen ohne Auto in den Daten: "
      f"{int(((akt.aktion == 'tanken') & (akt.auto != 1)).sum())}")
# =============================================================================
# 2e) PADM-Kette
# =============================================================================
print("\n2e) PADM-Kette")
KANAELE = ["app", "cb", "radio", "batterieradio", "sirene", "nachbarn", "social"]
empfang = {k: float(personen[f"kanal_{k}"].mean()) for k in KANAELE}
print("   Kanal verfügbar (Anteil):", {k: round(v, 2) for k, v in empfang.items()})
QUELLEN = ["radio", "internet", "nachbarn", "anlaufstelle", "aushang"]
info_quelle = {q: float(personen[f"info_{q}"].mean()) for q in QUELLEN}
print("   Informationsquelle (Anteil):", {k: round(v, 2) for k, v in info_quelle.items()})
padm, padm_linear = {}, {}
for s in ["beachten", "verstehen"]:
    df = personen[[s, "vertrauen_behoerden_c"]].dropna()
    # (i) latente Beziehung in Skalenpunkten: kleines Strukturgleichungsmodell
    #     F_beachten ~ F_vertrauen (semopy). Eine Regression von Faktorwerten auf Faktorwerte
    #     wäre verzerrt (beide sind "geschrumpft"). Umrechnung in die Metrik der Skala:
    #     Faktor × mittlere Ladung (sog. Effekt-Kodierung), Mittelwert = Mittel der Items.
    i_s, i_v = item_spalten(s), item_spalten("vertrauen_behoerden")
    sem_d = personen.loc[REFERENZ_MASKE(personen), i_s + i_v].dropna()
    sem = semopy.Model(f"F_s =~ {' + '.join(i_s)}\nF_v =~ {' + '.join(i_v)}\nF_s ~ F_v")
    sem.fit(sem_d)
    tab = sem.inspect()
    lad = tab[tab.op == "~"].set_index("lval")["Estimate"].astype(float)
    reg = tab[(tab.op == "~") & (tab.lval == "F_s") & (tab.rval == "F_v")].iloc[0]
    faktor = lad[i_s].mean() / lad[i_v].mean()
    steigung, steigung_se = float(reg.Estimate) * faktor, float(reg["Std. Err"]) * faktor
    m_s, m_v = sem_d[i_s].mean().mean(), sem_d[i_v].mean().mean()
    achse = m_s - steigung * (m_v - 3)
    achse_se = float(sem_d[i_s].mean(1).std(ddof=1) / np.sqrt(len(sem_d)))
    padm_linear[s] = ({"Intercept": achse, "vertrauen_behoerden_c": steigung},
                      {"Intercept": achse_se, "vertrauen_behoerden_c": steigung_se})
    # (ii) für das ABM eine Wahrscheinlichkeit: P(Skala > 3, also "eher ja") je Vertrauen.
    #      Das ABM würfelt das EINMAL je Person (Personeneigenschaft, Review 2 K1).
    df["ja"] = (df[s] > 3).astype(int)
    lg = smf.logit("ja ~ vertrauen_behoerden_c", df).fit(disp=False)
    padm[s] = {"Intercept": float(lg.params["Intercept"]),
               "vertrauen_behoerden_c": float(lg.params["vertrauen_behoerden_c"])}
    p0 = 1 / (1 + np.exp(-padm[s]["Intercept"]))
    print(f"   {s:9s}: P(eher ja) bei mittlerem Vertrauen = {p0:.0%}, "
          f"Logit-Steigung je Skalenpunkt Vertrauen = {padm[s]['vertrauen_behoerden_c']:.2f}")

# =============================================================================
# 2f) Parameter Recovery (nur mit simulierten Daten: dort kennt man die wahren Werte)
# =============================================================================
if wahr is not None:
    print("\n2f) Geschätzt vs. wahr (95-%-Intervall = Schätzung ± 1,96 SE)")
    print("   Achtung: Das ist eine VERIFIKATION des Schätzers, keine Validierung des Modells.")
    print("   Seit Review 2 enthalten die Daten Messfehler, Akquieszenz, einen Methodenfaktor und")
    print("   Person×Vignette-Varianz, die das Schätzmodell nicht kennt -> kleine Verzerrungen sind zu erwarten.")
    zeilen = []
    for k, v in wahr["handeln"].items():
        zeilen.append(("Hazard", k, v, beta[k], se[k]))
    zeilen.append(("Hazard", "game_verschiebung", wahr["game_verschiebung"], game_versch, se.get("game", np.nan)))
    zeilen.append(("Hazard", "sd_person", wahr["sd_person"], sd_person, sd_person * se["log_sigma"]))
    for r, ks in wahr["reaktion"].items():
        for k, v in ks.items():
            zeilen.append((f"Reaktion: {r}", k, v, reaktion_param[r][k], reaktion_se[r][k]))
    for a, ks in wahr["aktion"].items():
        for k, v in ks.items():
            if k in aktion_param[a]:
                zeilen.append((f"Ziel: {a}", k, v, aktion_param[a][k], aktion_se[a][k]))
    for s, ks in wahr["padm_latent"].items():
        for k, v in ks.items():
            zeilen.append((f"PADM: {s}", k, v, padm_linear[s][0][k], padm_linear[s][1][k]))
    rec = pd.DataFrame(zeilen, columns=["modell", "parameter", "wahr", "geschaetzt", "se"])
    rec["verzerrung"] = rec["geschaetzt"] - rec["wahr"]
    rec["im_95_intervall"] = rec["verzerrung"].abs() <= 1.96 * rec["se"]
    print(rec.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    for teil in ["Hazard", "Reaktion", "Ziel", "PADM"]:
        t = rec[rec.modell.str.startswith(teil)]
        print(f"   {teil:9s}: {t.im_95_intervall.mean():.0%} der wahren Werte im 95-%-Intervall "
              f"({len(t)} Parameter)")
    print(f"   Insgesamt {rec.im_95_intervall.mean():.0%} (erwartet ≈ 95 % ohne Fehlspezifikation).")
    rec.to_csv(ERG / "parameter_recovery.csv", index=False)

    # Recovery-Grafik: drei Felder
    fig, axs = plt.subplots(1, 3, figsize=(18, 11))
    for ax, teil, titel in [
            (axs[0], rec[rec.modell.isin(["Hazard"]) | rec.modell.str.startswith("PADM")],
             "Hazardmodell (Rate pro Stunde, cloglog) und PADM-Kette"),
            (axs[1], rec[rec.modell.str.startswith("Reaktion")], "Gesamtreaktion (Referenz adaptiv)"),
            (axs[2], rec[rec.modell.str.startswith("Ziel")], "Zielwahl (Referenz einkaufen, mit Verfügbarkeit)")]:
        teil = teil.reset_index(drop=True)
        y = np.arange(len(teil))[::-1]
        drin = teil["im_95_intervall"].to_numpy()
        ax.errorbar(teil["geschaetzt"][drin], y[drin], xerr=1.96 * teil["se"][drin], fmt="o",
                    color="tab:blue", label="geschätzt ± 95 % (enthält wahren Wert)")
        ax.errorbar(teil["geschaetzt"][~drin], y[~drin], xerr=1.96 * teil["se"][~drin], fmt="o",
                    color="tab:orange", label="geschätzt ± 95 % (wahrer Wert außerhalb)")
        ax.scatter(teil["wahr"], y, marker="x", color="tab:red", zorder=3, label="wahr (gesetzt)")
        ax.set_yticks(y, [f"{m.split(': ')[-1]} · {p}" for m, p in zip(teil.modell, teil.parameter)], fontsize=6.5)
        ax.axvline(0, color="gray", lw=0.8)
        ax.set_title(titel, fontsize=10)
        ax.grid(alpha=.3)
    griffe, texte = axs[0].get_legend_handles_labels()
    fig.legend(griffe, texte, loc="lower center", ncol=3, fontsize=8, bbox_to_anchor=(0.5, 0.02))
    fig.suptitle("Parameter Recovery (Verifikation des Schätzers, keine Validierung): "
                 f"{rec.im_95_intervall.mean():.0%} der wahren Werte im 95-%-Intervall")
    fig.text(0.01, 0.005, "Simulierte Daten mit Messfehler, Akquieszenz, Methodenfaktor und Person×Vignette-Varianz · "
             "PADM-Zeilen in Skalenpunkten, übrige in Logit- bzw. cloglog-Einheiten", fontsize=8, color="gray")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(ERG / "16_parameter_recovery.png", dpi=150)
    plt.close(fig)

parameter = {
    "link": "cloglog",              # Rate pro Stunde: P = 1 − exp(−exp(eta))
    "handeln": beta,
    "sd_person": sd_person,
    "game_verschiebung": game_versch if np.isfinite(game_versch) else 0.0,
    "aktion": aktion_param,
    "aktionen": aktionen,
    "verfuegbarkeit": VERFUEGBARKEIT,
    "reaktion": reaktion_param,
    "reaktion_detail": {"horten": horten_anteil},
    "padm": {"empfang": empfang, "beachten": padm["beachten"], "verstehen": padm["verstehen"],
             "info_quelle": info_quelle,
             # latente Steigung Beachten je Skalenpunkt Vertrauen (für den Vertrauens-Hebel im ABM)
             "beachten_steigung": float(padm_linear["beachten"][0]["vertrauen_behoerden_c"])},
    # Kovarianzmatrix der Hazard-Koeffizienten (inkl. log_stunde, game, log_sigma): damit
    # kann 05_kipppunkte.py die Schätzunsicherheit bis zum Kipppunkt weiterreichen
    "handeln_kovarianz": {"namen": fit["namen"], "matrix": np.asarray(fit["vcov"]).round(8).tolist()},
    "messung": {"cfa": cfa_guete, "reliabilitaet_omega": dict(zip(rel.skala, rel.omega.round(3)))},
}
(DATEN / "parameter.json").write_text(json.dumps(parameter, indent=2, ensure_ascii=False))
print("\nParameter gespeichert in daten/parameter.json")
