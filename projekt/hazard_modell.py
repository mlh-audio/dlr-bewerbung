"""
Diskretes Hazardmodell mit Random Intercept (cloglog-Link) – eigener ML-Schätzer
================================================================================

Wird von 02_auswertung.py (eine Schätzung) und 06_power_analyse.py (hunderte
Schätzungen) benutzt. Gleiches Modell wie in R:

    glmer(handeln ~ ... + (1 | person), family = binomial(link = "cloglog"),
          offset = log(intervall_h), nAGQ = 15)

nur dass hier die Dauer-Variable log(stunde) INNERHALB des Intervalls exakt
berücksichtigt wird (siehe unten) statt nur über den Offset.

WARUM CLOGLOG?
Die Kern-Vignetten fragen nach Zeiträumen unterschiedlicher Länge ("zwischen 3 und
12 Stunden"), das Serious Game nach einzelnen Stunden. Das ABM braucht eine Rate PRO
STUNDE. Nimmt man an, dass in jeder Stunde h unabhängig mit der Rate
    λ_h = exp(eta_h)          (eta_h = linearer Prädiktor in Stunde h)
losgegangen wird, dann gilt für ein Intervall mit den Stunden a+1 … b:
    P(mindestens einmal losgehen) = 1 − exp(−Σ_h λ_h)
Mit konstanter Rate wäre das 1 − exp(−λ · Länge), also cloglog(P) = eta + log(Länge):
der berühmte Offset. Hier ändert sich eta innerhalb des Intervalls nur über
β_logh · log(h); darum rechnen wir die Summe exakt:
    Σ_h λ_h = exp(x·β + u) · S(β_logh),   S(b) = Σ_{h=a+1}^{b} h^b
Für eine einzelne Spielstunde ist S = h^b, also genau eta = x·β + b·log(h) + u.

RANDOM INTERCEPT
Jede Person hat eine eigene Neigung u ~ N(0, σ²). Sie wird per Gauß-Hermite-Quadratur
"herausintegriert" (15 Stützstellen, nicht-adaptiv; bei σ um 0.8 unkritisch).
Ohne Random Intercept würde der Selektionseffekt im Spiel-Log (wer früh handelt,
scheidet aus) den Spiel-Effekt verzerren – das war schon in der alten Version so.

Der Gradient wird analytisch berechnet (schnell); die Standardfehler kommen aus der
numerisch differenzierten Hesse-Matrix (wie die "Wald"-SE in glmer).
"""
import numpy as np
from scipy.optimize import minimize

GH_T, GH_W = np.polynomial.hermite.hermgauss(15)
GH_LOGW = np.log(GH_W / np.sqrt(np.pi))


class Daten:
    """Alles, was der Schätzer braucht, nach Person sortiert.

    X       – Designmatrix der in der Zeile konstanten Prädiktoren (inkl. Intercept)
    y       – 0/1: in diesem Intervall losgegangen
    von,bis – Intervall (Stunden von+1 … bis)
    person  – Personen-Index (beliebige Codes)"""

    def __init__(self, X, y, von, bis, person, namen):
        ordnung = np.argsort(person, kind="stable")
        self.X = np.asarray(X, float)[ordnung]
        self.y = np.asarray(y, float)[ordnung]
        von = np.asarray(von, int)[ordnung]
        bis = np.asarray(bis, int)[ordnung]
        person = np.asarray(person)[ordnung]
        self.namen = list(namen)
        self.start = np.flatnonzero(np.r_[True, person[1:] != person[:-1]])
        # Zeile -> Personennummer 0 … P−1 (für das Zurückverteilen der Posterior-Gewichte)
        self.pidx = np.cumsum(np.r_[0, (person[1:] != person[:-1]).astype(int)])
        # Nur wenige verschiedene Intervalle -> S(b) je Intervall-Typ einmal berechnen
        paare, self.iidx = np.unique(np.c_[von, bis], axis=0, return_inverse=True)
        self.iidx = self.iidx.ravel()
        self.stunden = [np.arange(a + 1, b + 1) for a, b in paare]


def _s_und_ableitung(d, b):
    """S(b) = Σ h^b und S'(b)/S(b) = gewichtetes Mittel von log h, je Intervall-Typ."""
    S = np.array([np.sum(h ** b) for h in d.stunden])
    D = np.array([np.sum(h ** b * np.log(h)) for h in d.stunden]) / S
    return S[d.iidx], D[d.iidx]


def negloglik_und_gradient(theta, d):
    """theta = (β für die Spalten von X …, β_logh, log σ)."""
    k = d.X.shape[1]
    beta, b_logh, log_sigma = theta[:k], theta[k], theta[k + 1]
    u = np.sqrt(2) * np.exp(log_sigma) * GH_T                 # Stützstellen (K,)
    S, D = _s_und_ableitung(d, b_logh)
    basis = np.exp(np.clip(d.X @ beta, -50, 50)) * S          # Σ_h exp(x·β + b log h)
    lam = basis[:, None] * np.exp(u)[None, :]                 # (Zeilen, K)
    y = d.y[:, None]
    # Log-Likelihood je Zeile und Stützstelle: y·log(1 − e^−λ) − (1 − y)·λ
    ll = y * np.log(-np.expm1(-np.maximum(lam, 1e-300))) - (1 - y) * lam
    l_ik = np.add.reduceat(ll, d.start, axis=0) + GH_LOGW      # (Personen, K)
    L_i = np.logaddexp.reduce(l_ik, axis=1)
    pi = np.exp(l_ik - L_i[:, None])[d.pidx]                  # Posterior-Gewichte je Zeile
    # dℓ/dλ · λ  =  (y / (e^λ − 1) − (1 − y)) · λ
    # λ / (e^λ − 1) wird für großes λ winzig; Begrenzung auf 700 verhindert einen Überlauf
    A = (y / np.expm1(np.clip(lam, 1e-300, 700)) - (1 - y)) * lam
    Q = np.sum(pi * A, axis=1)
    grad = np.concatenate([d.X.T @ Q, [np.sum(Q * D)], [np.sum(pi * A * u[None, :])]])
    return -L_i.sum(), -grad


def schaetzen(d, start=None, standardfehler=True):
    """Maximum-Likelihood-Schätzung. Gibt dict mit beta, se, sigma usw. zurück."""
    k = d.X.shape[1]
    if start is None:
        start = np.zeros(k + 2)
        start[0] = -6.0                    # Intercept: seltene Ereignisse pro Stunde
        start[k] = 0.5                     # β_logh
        start[k + 1] = np.log(0.5)         # log σ
    erg = minimize(negloglik_und_gradient, start, args=(d,), jac=True, method="L-BFGS-B",
                   options={"maxiter": 500})
    theta = erg.x
    aus = {"theta": theta, "konvergiert": bool(erg.success), "negloglik": float(erg.fun),
           "namen": d.namen + ["log_stunde", "log_sigma"]}
    if standardfehler:
        # Hesse-Matrix = Ableitung des Gradienten, zentrale Differenzen
        n, eps = len(theta), 1e-4
        H = np.zeros((n, n))
        for j in range(n):
            e = np.zeros(n); e[j] = eps
            H[:, j] = (negloglik_und_gradient(theta + e, d)[1]
                       - negloglik_und_gradient(theta - e, d)[1]) / (2 * eps)
        H = (H + H.T) / 2
        # Seit Nachtrag 10 (Statistikprüfung S1): Kommt ein seltenes Merkmal (z. B. medizinisches
        # Gerät, 2 %) in einer kleinen Stichprobe gar nicht vor, ist seine Spalte konstant 0 und
        # die Hesse-Matrix singulär. Früher wurden dann ALLE Standardfehler NaN und der Lauf galt
        # als nicht konvergiert – die "Power" für β_nachbarn war dann in Wahrheit die Rate, mit
        # der das seltene Merkmal überhaupt vorkam. Jetzt wird nur der nicht schätzbare Parameter
        # (Spalte ohne Streuung, außer dem Intercept) ausgeklammert; die übrigen SE bleiben gültig.
        frei = np.ones(n, bool)
        for j in range(d.X.shape[1]):
            if d.namen[j] != "Intercept" and np.ptp(d.X[:, j]) == 0:
                frei[j] = False
        aus["se"] = np.full(n, np.nan)
        aus["vcov"] = np.full((n, n), np.nan)
        aus["nicht_schaetzbar"] = [nm for nm, f in zip(aus["namen"], frei) if not f]
        try:
            v = np.linalg.inv(H[np.ix_(frei, frei)])   # Kovarianzmatrix (für Unsicherheit im ABM)
            aus["vcov"][np.ix_(frei, frei)] = v
            aus["se"][frei] = np.sqrt(np.diag(v))
        except np.linalg.LinAlgError:
            aus["konvergiert"] = False
    return aus
