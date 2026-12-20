"""
Skalen und PMT-Indizes – EINE gemeinsame Definition für Auswertung und ABM
=========================================================================

Variablennamen: verbindlich laut survey/variablen_pmt_padm.md (Thread Fragebogen).

Theorie (Quellen vor Veröffentlichung prüfen):
  - PMT, Protection Motivation Theory (Rogers 1975, 1983; Meta-Analyse Floyd,
    Prentice-Dunn & Rogers 2000): Bedrohungseinschätzung und Bewältigungseinschätzung.
  - PADM, Protective Action Decision Model (Lindell & Perry 2012): Warnung empfangen,
    beachten, verstehen; Wahrnehmung der Akteure (Vertrauen, Verantwortung);
    Informationssuche.

SEIT REVIEW 2 (17.12.2026): Messfehler ernst nehmen
---------------------------------------------------
Bis Nachtrag 6 wirkten die "wahren" Effekte in der Simulation direkt auf die
BEOBACHTETEN Skalenmittelwerte. Dann gibt es keinen Messfehler-Bias, und die
Parameter Recovery ist zirkulär (Review 2, K5). Jetzt gilt:

  - 01_survey_simulieren.py legt die Effekte auf die LATENTEN Konstrukte. Die Items
    entstehen aus einem Faktormodell (unterschiedliche Ladungen und Messfehler,
    Ja-Sage-Stil), wie in echten Daten.
  - Benutzt man als Prädiktor einfach den Skalenmittelwert, werden die Effekte
    unterschätzt ("Abschwächung durch Messfehler", attenuation). Mit Reliabilität 0,7
    wird ein Effekt grob um 30 % kleiner.
  - Gegenmittel hier: REGRESSIONS-FAKTORWERTE. Für jede Person wird der erwartete
    latente Wert gegeben ihrer Antworten berechnet:   f̂ = E[F | Items] = Φ Λ' Σ⁻¹ (x − μ)
    (Λ = Ladungen, Φ = Korrelationen der Faktoren, Σ = Kovarianz der Items).
    Diese Werte sind zur Mitte "geschrumpft": Wer zufällig extrem antwortet, wird
    zurückgenommen. Als Prädiktor eingesetzt, gleicht das die Abschwächung
    weitgehend aus (Regressionskalibrierung; der Gedanke steht in vielen
    Lehrbüchern zu Messfehlermodellen – Quelle vor Veröffentlichung prüfen).
  - Die Kennwerte (μ, Λ, Φ, Θ) werden NUR aus der Referenzstichprobe geschätzt
    (Standard: alle Zeilen; mit echten Daten: Schalter in 02). So verschieben angehängte
    Personen die Werte der anderen nicht (Review 2, W2).

Messmodell je Skala:
  - 3 Items: Ein-Faktor-Modell (Maximum Likelihood) -> Ladungen λ und Messfehler θ
  - 2 Items: tau-äquivalent angenommen (beide Ladungen gleich, λ² = Kovarianz der Items)
  - 1 Item (verantwortung_behoerden): keine Korrektur möglich, Wert − 3
Φ (Korrelationen der Faktoren) = Korrelation der Skalenwerte, minderungskorrigiert
(r / √(Rel_a · Rel_b)).

Ausgabe-Spalten (zusätzlich zu den Items):
  <skala>            – Skalenmittelwert (beobachtet; für Beschreibung und Reliabilität)
  <skala>_fw         – Faktorwert in der Metrik der Skala (1–5)
  bedrohung, bewaeltigung – PMT-Indizes, SD des LATENTEN Index = 1 (aus Faktorwerten)
  bedrohung_x_bewaeltigung
  furcht_c, vertrauen_behoerden_c, vertrauen_hilfsorg_c, vertrauen_medien_c,
  info_suche_c, beachten_c, verstehen_c, kosten_c – Faktorwert − 3 (Skalenmitte)
  verantwortung_behoerden_c – Einzelitem − 3
  schwere_c, selbstwirksamkeit_c, alter_10 – wie bisher (Rückwärtskompatibilität)
"""
import numpy as np
import pandas as pd
from statsmodels.multivariate.factor import Factor

# Likert-Skalen mit je 3 Items (1–5). Skalenwert = Mittelwert, wenn >= 2 Items gültig.
SKALEN_3 = ["schwere", "verwund", "belohn", "wirks", "selbstw", "kosten", "furcht",
            "beachten", "verstehen", "info_suche"]
# Zweier-Skalen der Akteurswahrnehmung (Vertrauenswürdigkeit + Expertise): beide gültig
SKALEN_2 = ["vertrauen_behoerden", "vertrauen_hilfsorg", "vertrauen_medien"]
# Einzelitem (PADM: Schutzverantwortung der Behörden, AK01_07)
EINZEL = ["verantwortung_behoerden"]

# Bedrohung und Bewältigung: welche Faktoren mit welchem Vorzeichen
INDEX = {"bedrohung": {"schwere": 1, "verwund": 1, "belohn": -1},
         "bewaeltigung": {"wirks": 1, "selbstw": 1, "kosten": -1}}


def item_spalten(skala):
    """Namen der Item-Spalten. Infosuche hatte zuerst nur ein Item ("info_suche");
    seit Review 2 gibt es info_suche_2 und info_suche_3 dazu."""
    if skala == "info_suche":
        return ["info_suche", "info_suche_2", "info_suche_3"]
    k = 3 if skala in SKALEN_3 else 2
    return [f"{skala}_{i}" for i in range(1, k + 1)]


def skalenname(skala):
    """Spalte für den Skalenmittelwert (bei Infosuche ist "info_suche" schon Item 1)."""
    return "info_suche_m" if skala == "info_suche" else skala


def z(x):
    """z-Standardisierung mit Stichproben-Mittelwert und -SD."""
    return (x - x.mean()) / x.std(ddof=1)


def messmodell(df, referenz=None):
    """Schätzt das Messmodell (μ, Λ, Θ, Φ) aus den Referenzzeilen.
    Gibt ein dict zurück, das faktorwerte() und 02 (Reliabilität) benutzen."""
    ref = df if referenz is None else df[referenz]
    skalen = [s for s in SKALEN_3 + SKALEN_2 if all(c in df for c in item_spalten(s))]
    items, lam, theta, mu, rel = [], [], [], [], {}
    zu = []                                   # zu welchem Faktor gehört das Item
    for j, s in enumerate(skalen):
        cols = item_spalten(s)
        x = ref[cols].dropna()
        S = np.cov(x.to_numpy(float).T)
        if len(cols) == 3:
            fa = Factor(x.to_numpy(float), n_factor=1, method="ml").fit()
            l = np.abs(fa.loadings[:, 0]) * np.sqrt(np.diag(S))      # in Item-Einheiten
            t = np.maximum(np.diag(S) - l ** 2, 1e-3)
        else:                                  # tau-äquivalent
            l = np.full(2, np.sqrt(max(S[0, 1], 1e-3)))
            t = np.maximum(np.diag(S) - l ** 2, 1e-3)
        items += cols
        lam += list(l)
        theta += list(t)
        mu += list(x.mean().to_numpy())
        zu += [j] * len(cols)
        rel[s] = l.sum() ** 2 / (l.sum() ** 2 + t.sum())            # Omega bzw. Alpha
    # Φ: minderungskorrigierte Korrelationen der Skalenmittelwerte
    mittel = pd.DataFrame({s: ref[item_spalten(s)].mean(1) for s in skalen})
    R = mittel.corr().to_numpy()
    r = np.array([rel[s] for s in skalen])
    Phi = R / np.sqrt(np.outer(r, r))
    np.fill_diagonal(Phi, 1.0)
    # sicherstellen, dass Φ eine gültige Korrelationsmatrix ist (kleinster Eigenwert > 0)
    w, V = np.linalg.eigh(Phi)
    if w.min() < 0.01:
        Phi = V @ np.diag(np.maximum(w, 0.01)) @ V.T
        d = np.sqrt(np.diag(Phi))
        Phi = Phi / np.outer(d, d)
    L = np.zeros((len(items), len(skalen)))
    L[np.arange(len(items)), zu] = lam
    return {"skalen": skalen, "items": items, "L": L, "theta": np.array(theta),
            "mu": np.array(mu), "Phi": Phi, "rel": rel,
            "lam_mittel": {s: float(np.mean(np.array(lam)[np.array(zu) == j]))
                           for j, s in enumerate(skalen)},
            "skala_mittel": {s: float(mittel[s].mean()) for s in skalen}}


def faktorwerte(df, mm):
    """Regressions-Faktorwerte f̂ = Φ Λ' Σ⁻¹ (x − μ) je Person (Faktor-SD = 1).
    Fehlende Items: nur die beantworteten Items gehen ein (eigenes Σ je Muster)."""
    X = df[mm["items"]].to_numpy(float)
    L, Phi, Th, mu = mm["L"], mm["Phi"], np.diag(mm["theta"]), mm["mu"]
    Sigma = L @ Phi @ L.T + Th
    F = np.full((len(df), len(mm["skalen"])), np.nan)
    muster = ~np.isnan(X)
    for m in np.unique(muster, axis=0):
        if not m.any():
            continue
        zeilen = (muster == m).all(1)
        A = Phi @ L[m].T @ np.linalg.inv(Sigma[np.ix_(m, m)])
        F[zeilen] = (X[zeilen][:, m] - mu[m]) @ A.T
    return F


def skalen_bilden(df, referenz=None):
    """Fügt Skalenwerte, Faktorwerte, PMT-Indizes und zentrierte Prädiktoren hinzu
    (gibt Kopie zurück). referenz: boolesche Maske der Zeilen, aus denen das
    Messmodell geschätzt wird (Standard: alle)."""
    d = df.copy()
    # 1) Beobachtete Skalenmittelwerte (für Beschreibung, Reliabilität, Abbildungen)
    for s in SKALEN_3:
        cols = item_spalten(s)
        if all(c in d for c in cols):
            gueltig = d[cols].notna().sum(1)
            d[skalenname(s)] = d[cols].mean(1).where(gueltig >= 2)
    for s in SKALEN_2:
        cols = item_spalten(s)
        if all(c in d for c in cols):
            d[s] = d[cols].mean(1, skipna=False)

    # Bisherige zentrierte Prädiktoren (Rückwärtskompatibilität: Web-Demo, Spiel)
    if "schwere" in d:
        d["schwere_c"] = d["schwere"] - 3
    if "selbstw" in d:
        d["selbstwirksamkeit_c"] = d["selbstw"] - 3
    if "alter" in d:
        d["alter_10"] = d["alter"] / 10
    if "verantwortung_behoerden" in d:
        d["verantwortung_behoerden_c"] = d["verantwortung_behoerden"] - 3

    if not all(s in d for s in ["verwund", "belohn", "wirks", "kosten"]):
        return d                               # alte Dateien ohne PMT-Items

    # 2) Messmodell und Faktorwerte
    mm = messmodell(d, referenz)
    F = faktorwerte(d, mm)
    sk = mm["skalen"]
    for j, s in enumerate(sk):
        # in der Metrik der Skala: Mittelwert + mittlere Ladung × Faktorwert
        d[f"{s}_fw"] = mm["skala_mittel"][s] + mm["lam_mittel"][s] * F[:, j]
    # 3) PMT-Indizes: Linearkombination der Faktorwerte, geteilt durch die SD der
    #    LATENTEN Kombination (aus Φ). Dadurch hat der latente Index SD 1, und die
    #    geschätzten Effekte sind direkt mit den wahren vergleichbar.
    for name, gew in INDEX.items():
        c = np.array([gew.get(s, 0) for s in sk], float)
        sd_latent = np.sqrt(c @ mm["Phi"] @ c)
        d[name] = (F @ c) / sd_latent
    d["bedrohung_x_bewaeltigung"] = d["bedrohung"] * d["bewaeltigung"]
    # 4) Zentrierte Prädiktoren aus den Faktorwerten (Skalenmitte 3)
    for s, neu in [("furcht", "furcht_c"), ("vertrauen_behoerden", "vertrauen_behoerden_c"),
                   ("vertrauen_hilfsorg", "vertrauen_hilfsorg_c"),
                   ("vertrauen_medien", "vertrauen_medien_c"), ("info_suche", "info_suche_c"),
                   ("beachten", "beachten_c"), ("verstehen", "verstehen_c"), ("kosten", "kosten_c")]:
        if f"{s}_fw" in d:
            d[neu] = d[f"{s}_fw"] - 3
    return d
