"""
Werkzeugkasten für die Synthese: IPU, ganzzahlige Ziehung (TRS), Verteilung auf 100-m-Zellen.
==============================================================================================

Alles in numpy selbst geschrieben, damit man jeden Schritt nachvollziehen kann.

1) IPU – Iterative Proportional Updating (Ye, Konduri, Pendyala, Sana & Waddell 2009)
-------------------------------------------------------------------------------------
Problem: Wir haben Seed-Haushalte i = 1 … N und Zielwerte („Ränder“) C_j für
  * HAUSHALTS-Merkmale (z. B. „Zahl der Zweipersonenhaushalte“), und
  * PERSONEN-Merkmale (z. B. „Zahl der 70- bis 79-Jährigen“) GLEICHZEITIG.
Gesucht sind Gewichte w_i, so dass für jede Spalte j gilt:  Σ_i A_ij · w_i ≈ C_j.
A ist die „Häufigkeitsmatrix“: A_ij = 1, wenn Haushalt i zur Haushaltskategorie j gehört,
bzw. A_ij = Zahl der Personen in Haushalt i, die zur Personenkategorie j gehören.

Das klassische IPF (iterative proportional fitting) kann nur EINE Ebene anpassen. IPU geht
reihum durch alle Spalten j und skaliert die Gewichte aller Haushalte, die in Spalte j
vorkommen (A_ij > 0), mit demselben Faktor  C_j / Σ_i A_ij w_i.  Danach stimmt Spalte j
genau; die anderen Spalten verrutschen etwas.  Nach vielen Runden pendelt sich das ein.
Als Gütemaß nimmt Ye et al. die mittlere absolute relative Abweichung
    δ = (1/J) Σ_j |Σ_i A_ij w_i − C_j| / C_j
und bricht ab, wenn sich δ kaum noch ändert.  Haushalts- und Personenränder lassen sich
meist nicht beide exakt treffen (sie widersprechen sich leicht, schon wegen der
Zensus-Geheimhaltung) – IPU findet einen guten Kompromiss.

2) TRS – Truncate, Replicate, Sample (Lovelace & Ballas 2013)
--------------------------------------------------------------
Gewichte sind Kommazahlen (z. B. 2,37), Menschen nicht.  TRS: Jeder Haushalt wird
floor(w) Mal kopiert (2 Kopien); die Reste (0,37) werden als Ziehungswahrscheinlichkeiten
benutzt, um genau so viele weitere Haushalte zu ziehen, wie die Reste zusammen ergeben.
So bleibt die Gesamtzahl erhalten und der Zufall wirkt nur auf die Nachkommastellen.

3) Verteilung auf 100-m-Zellen
------------------------------
IPU rechnen wir je ZONE (1-km-Zelle, kleine zusammengelegt), weil einzelne 100-m-Zellen
für eine stabile Gewichtung zu klein sind.  Danach verteilen wir die Haushalte der Zone
auf ihre 100-m-Zellen:  Jede Zelle hat eine feste Kapazität (Einwohner laut Zensus).  Jeder
Haushalt geht in eine Zelle, in der noch Platz ist und deren noch „offene“ Zensuszahlen
(Haushaltsgröße, Altersgruppen) am besten zu ihm passen – mit etwas Zufall (Gumbel-Rauschen,
das entspricht einer Ziehung proportional zur Passung).  Am Ende sorgt eine Reparatur
(Haushalte verschieben/tauschen) dafür, dass jede Zelle GENAU ihre Einwohnerzahl hat.
"""
import numpy as np


# ---------------------------------------------------------------------------
# 1) IPU
# ---------------------------------------------------------------------------
def ipu(A, C, max_runden=1000, toleranz=1e-6, w0=None):
    """Iterative Proportional Updating.

    A : (N × J) Häufigkeitsmatrix (Haushaltsspalten 0/1, Personenspalten = Anzahl)
    C : (J,) Zielwerte; Spalten mit C_j = 0 setzen die Gewichte aller betroffenen
        Haushalte auf 0 (die Kategorie gibt es in der Zone nicht).
    Gibt (w, delta_verlauf) zurück.
    """
    A = np.asarray(A, float)
    C = np.asarray(C, float)
    N, J = A.shape
    w = np.ones(N) if w0 is None else np.asarray(w0, float).copy()
    besetzt = [np.flatnonzero(A[:, j] > 0) for j in range(J)]     # wer kommt in Spalte j vor?
    verlauf = []
    delta_alt = np.inf
    for _ in range(max_runden):
        for j in range(J):
            idx = besetzt[j]
            if len(idx) == 0:
                continue
            ist = A[idx, j] @ w[idx]
            if ist > 0:
                w[idx] *= C[j] / ist                                 # Spalte j exakt treffen
        geschaetzt = A.T @ w
        ok = C > 0
        delta = np.mean(np.abs(geschaetzt[ok] - C[ok]) / C[ok])
        verlauf.append(delta)
        if abs(delta_alt - delta) < toleranz:                      # Ye et al.: Änderung von δ klein
            break
        delta_alt = delta
    return w, np.array(verlauf)


# ---------------------------------------------------------------------------
# 2) TRS
# ---------------------------------------------------------------------------
def trs(w, rng, ziel=None):
    """Truncate-Replicate-Sample.  Gibt die ganzzahlige Anzahl Kopien je Seed-Haushalt zurück.
    ziel: gewünschte Gesamtzahl (Standard: gerundete Summe der Gewichte)."""
    w = np.asarray(w, float)
    ganz = np.floor(w).astype(int)
    rest = w - ganz
    ziel = int(round(w.sum())) if ziel is None else int(ziel)
    k = ziel - ganz.sum()                     # wie viele noch über die Reste gezogen werden
    if k > 0:
        p = rest / rest.sum() if rest.sum() > 0 else np.full(len(w), 1 / len(w))
        k = min(k, int((p > 0).sum()))
        extra = rng.choice(len(w), size=k, replace=False, p=p)
        ganz[extra] += 1
    elif k < 0:                               # (kommt nur vor, wenn ziel < Summe der Ganzzahlen)
        for _ in range(-k):
            kand = np.flatnonzero(ganz > 0)
            ganz[rng.choice(kand)] -= 1
    return ganz


def personen_genau_treffen(kopien, groesse, w, ziel_personen, rng, max_schritte=100000):
    """Ändert die Kopienzahlen so, dass die Personenzahl GENAU ziel_personen ist.
    Zu viele -> Haushalte entfernen (Größe ≤ Überschuss, gewichtet nach Kopienzahl);
    zu wenige -> Haushalte ergänzen (Größe ≤ Fehlbetrag, gewichtet nach IPU-Gewicht).
    Nur am Rand nötig (TRS trifft die Personenzahl fast, aber nicht genau)."""
    kopien = kopien.copy()
    for _ in range(max_schritte):
        d = ziel_personen - int(kopien @ groesse)
        if d == 0:
            return kopien
        if d > 0:
            kand = np.flatnonzero((groesse <= d) & (w > 0))
            if len(kand) == 0:
                kand = np.flatnonzero(groesse <= d)
            p = w[kand] / w[kand].sum() if w[kand].sum() > 0 else None
            kopien[rng.choice(kand, p=p)] += 1
        else:
            kand = np.flatnonzero((groesse <= -d) & (kopien > 0))
            if len(kand) == 0:                 # nur große Haushalte da: einen raus, dann auffüllen
                kand = np.flatnonzero(kopien > 0)
            kopien[rng.choice(kand, p=kopien[kand] / kopien[kand].sum())] -= 1
    raise RuntimeError("Personenzahl ließ sich nicht genau treffen")


# ---------------------------------------------------------------------------
# 3) Verteilung auf Zellen
# ---------------------------------------------------------------------------
def auf_zellen_verteilen(groesse, alter_zaehler, kap, n_gr, m_alt, rng, glaettung=1.0):
    """Verteilt Haushalte (oder GU-Personen) einer Zone auf deren 100-m-Zellen.

    groesse       (H,)      Personen je Haushalt
    alter_zaehler (H × K)   Personen je Altersklasse im Haushalt
    kap           (Z,)      Kapazität je Zelle (Personen, ganzzahlig, Summe = Σ groesse)
    n_gr          (Z × G)   Zensus: Haushalte je Größenklasse in der Zelle (NaN -> 0)
    m_alt         (Z × K)   Zensus: Personen je Altersklasse in der Zelle (NaN -> 0)
    Rückgabe: Zellindex je Haushalt.

    Punktzahl einer Zelle für einen Haushalt = log-Wahrscheinlichkeit, dass ein Haushalt dieser
    Größe und Altersmischung aus den in der Zelle NOCH OFFENEN Zensuszahlen stammt
    (mit Glättung durch den Zonen-Durchschnitt, weil viele Zensuswerte geheim/0 sind)
    + Gumbel-Rauschen (= Zufallsziehung proportional zur Passung).
    """
    H = len(groesse)
    Z, G = n_gr.shape
    kap = kap.astype(int).copy()
    rest = kap.copy()
    pi_gr = n_gr.sum(0) + 1e-9
    pi_gr = pi_gr / pi_gr.sum()
    pi_alt = m_alt.sum(0) + 1e-9
    pi_alt = pi_alt / pi_alt.sum()
    n_offen = n_gr.astype(float).copy()
    m_offen = m_alt.astype(float).copy()
    gr_klasse = np.minimum(groesse, G) - 1                 # 6+ -> letzte Klasse
    zelle = np.full(H, -1)
    # große Haushalte zuerst (sie sind am schwersten unterzubringen), innerhalb zufällig
    reihenfolge = np.lexsort((rng.random(H), -groesse))
    for i in reihenfolge:
        s = groesse[i]
        frei = rest >= s
        if not frei.any():                                 # passt nirgends: größte Lücke, Reparatur später
            c = int(np.argmax(rest))
        else:
            a = alter_zaehler[i]
            nk = np.maximum(n_offen, 0)
            mk = np.maximum(m_offen, 0)
            punkte = (np.log(nk[:, gr_klasse[i]] + glaettung * pi_gr[gr_klasse[i]])
                      - np.log(nk.sum(1) + glaettung)
                      + np.log(mk + glaettung * pi_alt) @ a
                      - s * np.log(mk.sum(1) + glaettung))
            punkte = np.where(frei, punkte + rng.gumbel(size=Z), -np.inf)
            c = int(np.argmax(punkte))
        zelle[i] = c
        rest[c] -= s
        n_offen[c, gr_klasse[i]] -= 1
        m_offen[c] -= alter_zaehler[i]
    _reparieren(zelle, groesse, kap, rng)
    return zelle


def _reparieren(zelle, groesse, kap, rng, max_schritte=200000):
    """Verschiebt/tauscht Haushalte, bis jede Zelle genau ihre Kapazität hat."""
    Z = len(kap)
    for _ in range(max_schritte):
        belegt = np.bincount(zelle, weights=groesse, minlength=Z).astype(int)
        diff = belegt - kap                       # > 0: zu voll, < 0: zu leer
        if not diff.any():
            return
        a = int(np.argmax(diff))                  # vollste Zelle
        b = int(np.argmin(diff))                  # leerste Zelle
        g = min(diff[a], -diff[b])
        in_a = np.flatnonzero(zelle == a)
        # 1) einen Haushalt mit Größe ≤ g von a nach b schieben (am liebsten genau g)
        pass_ = in_a[groesse[in_a] <= g]
        if len(pass_):
            beste = pass_[groesse[pass_] == groesse[pass_].max()]
            zelle[rng.choice(beste)] = b
            continue
        # 2) tauschen: Haushalt x aus a gegen y aus b mit 1 ≤ size(x) − size(y) ≤ g
        in_b = np.flatnonzero(zelle == b)
        getauscht = False
        for x in rng.permutation(in_a):
            unterschied = groesse[x] - groesse[in_b]
            ok = np.flatnonzero((unterschied >= 1) & (unterschied <= g))
            if len(ok):
                y = in_b[rng.choice(ok)]
                zelle[x], zelle[y] = b, a
                getauscht = True
                break
        if not getauscht:                         # Notlösung: kleinsten Haushalt trotzdem schieben
            zelle[in_a[np.argmin(groesse[in_a])]] = b
    raise RuntimeError("Zellverteilung ließ sich nicht reparieren")


def srmse(geschaetzt, beobachtet):
    """Standardisierter RMSE (Knudsen & Fotheringham 1986): RMSE geteilt durch den Mittelwert
    der beobachteten Tabellenzellen.  0 = perfekt; Werte unter ~0,2 gelten in der
    Literatur zur Bevölkerungssynthese meist als gut (Faustregel, zu prüfen)."""
    g = np.asarray(geschaetzt, float).ravel()
    b = np.asarray(beobachtet, float).ravel()
    ok = ~np.isnan(b) & ~np.isnan(g)
    if ok.sum() == 0 or b[ok].mean() == 0:
        return np.nan
    return float(np.sqrt(np.mean((g[ok] - b[ok]) ** 2)) / b[ok].mean())
