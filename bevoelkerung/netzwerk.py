"""
Soziales Mehrschichtennetz auf Haushaltsebene (Paket 2b, Plan report/paket_v2.md 1.4)
====================================================================================

ALLE PERSONEN UND KANTEN SIND SIMULIERT.  Das Netz hängt an den synthetischen Haushalten, die
aus Campus-File-Haushalten stammen.  Darum bleiben die Netzdateien lokal (agenten/netz/,
gitignored); veröffentlicht werden nur Kennzahlen.

Idee (Ansatz B in report/v2_umsetzung_recherche.md 1.2, Vorbild Guarino et al. 2021, zu prüfen)
--------------------------------------------------------------------------------------------
Knoten sind Haushalte (Bewohner einer Gemeinschaftsunterkunft je ein eigener Knoten, wie in
lade_fuer_abm).  Personen erben die Kanten ihres Haushalts.  Kanten entstehen nach einfachen,
offen gelegten Regeln aus Raum (100-m-Zellen, Koordinaten), Alter und Haushaltsform.  Alle
Größen sind Annahmen mit Spanne (netz_annahmen.json); sie sollen später aus Befragungsdaten
geschätzt werden (Namensgenerator, ERGM).

Schichten (raum["netz"], Schnittstelle abgestimmt mit C, siehe netz_schnittstelle.md)
  N       Nachbarschaft: Hausgemeinschaft (Gewicht 1,0) + nahe Nachbarn (Gewicht 0,5)   H × H
  N_haus  nur die Hausgemeinschaft (0/1), Teilmenge von N                                 H × H
  F       Familie in der Stadt (1,0)                                                     H × H
  B       Bekannte (0,5), Homophilie nach Alter, Distanzabfall                           H × H
  abstand_F, abstand_B   gleiche Struktur wie F/B, Wert = Luftlinie in Metern (Kanal: zu Fuß
                         bis 1 km, sonst Mobilfunk/Auto – die Regel liegt im ABM)
  P       Haushalt × ambulanter Pflegedienst (0/1, bipartit)                            H × K
  D       Haushalt × digitale Nachbarschaftsgruppe (0/1, bipartit)                      H × G
  verwandte_ausserhalb, isoliert   bool je Haushalt
  dienste  Tabelle je Pflegedienst: dienst, x, y (EPSG:3035), klienten_haushalte, klienten_personen
  hh       Haushaltsindex je Person (0 … H−1)
H × H-Matrizen: scipy.sparse CSR, symmetrisch, keine Diagonale (also nie eine Kante innerhalb
eines Haushalts).  Jedes Haushaltspaar steht in genau einer von F, N, B (Vorrang F > N > B),
damit nichts doppelt zählt.

Warum dünn besetzte Matrizen?  Ein Netz mit ~28.000 Knoten und ~150.000 Kanten als volle Matrix
hätte 784 Mio. Einträge.  CSR speichert nur die Kanten.  Eine Größe „Anteil meiner Kontakte, die
X tun“ ist dann eine Matrix-Vektor-Multiplikation A @ x / Grad (Millisekunden, keine Schleife).

Aufruf:
    .venv/bin/python bevoelkerung/netzwerk.py                 # beide Seeds, 20 Replikate
    .venv/bin/python bevoelkerung/netzwerk.py --replikate 1 --seed standard
Ausgabe: agenten/netz/{,ersatz_}netz_rNN.npz (lokal), daten/netz_kennzahlen*.csv (öffentlich)
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

ORDNER = Path(__file__).resolve().parent
if str(ORDNER) not in sys.path:
    sys.path.insert(0, str(ORDNER))
NETZ_ORDNER = ORDNER / "agenten" / "netz"
DATEN = ORDNER / "daten"
ANNAHMEN = json.loads((ORDNER / "netz_annahmen.json").read_text())
SEED_NR = {"standard": 1, "ersatz": 2}
HH_SCHICHTEN = ["N", "N_haus", "F", "B", "abstand_F", "abstand_B"]
BIPARTIT = ["P", "D"]


# --------------------------------------------------------------------------------------------
# Hilfen
# --------------------------------------------------------------------------------------------
def _symmetrisch(i, j, n, gewicht=1.0):
    """Ungerichtete 0/1-Matrix aus Kantenlisten (i, j): ohne Diagonale, Doppelte zusammengelegt."""
    i, j = np.asarray(i, np.int64), np.asarray(j, np.int64)
    ok = i != j
    i, j = i[ok], j[ok]
    a = sp.coo_matrix((np.ones(len(i), np.float32), (i, j)), shape=(n, n)).tocsr()
    a = a + a.T
    a.data[:] = gewicht                              # Mehrfachkanten → ein Wert
    a.sort_indices()
    return a.astype(np.float32)


def _ohne(a, b):
    """a ohne die Kanten, die in b vorkommen (Struktur von b, Werte egal)."""
    maske = b.copy()
    maske.data[:] = 1
    rest = a - a.multiply(maske)
    rest.eliminate_zeros()
    return rest.tocsr()


def _poisson_vorschlaege(rng, quelle, mittel):
    """Wiederholt jeden Index in quelle Poisson(mittel)-mal (eine Zeile je Kantenvorschlag)."""
    anz = rng.poisson(mittel, len(quelle))
    return np.repeat(quelle, anz)


def _deckeln(a, max_grad, rng):
    """Streicht zufällig Kanten, bis jeder Knoten höchstens max_grad hat (symmetrisch)."""
    for _ in range(10):
        grad = np.diff(a.indptr)
        zu_viel = np.flatnonzero(grad > max_grad)
        if len(zu_viel) == 0:
            return a
        coo = sp.triu(a, k=1).tocoo()
        # Kante streichen, wenn einer der Endpunkte zu viele hat, mit Wahrscheinlichkeit Überschuss/Grad
        ueber = np.maximum(grad - max_grad, 0) / np.maximum(grad, 1)
        p = np.maximum(ueber[coo.row], ueber[coo.col])
        bleibt = rng.random(len(p)) >= p
        a = _symmetrisch(coo.row[bleibt], coo.col[bleibt], a.shape[0], float(a.data.max(initial=1.0)))
    return a


# --------------------------------------------------------------------------------------------
# Haushaltstabelle
# --------------------------------------------------------------------------------------------
def haushalte(pers, replikat, seed):
    """Eine Zeile je Haushalt (sortiert nach haushalt_id) + Haushaltsindex je Person."""
    from bevoelkerung import koordinaten_zelle
    from masten import _ecke
    x, y = koordinaten_zelle(pers, replikat, seed)        # korrigierte Koordinaten (Paket 2a)
    p = pers.assign(x_k=x, y_k=y,
                    digital=((pers.kanal_app == 1) | (pers.kanal_social == 1)).astype(int),
                    ambulant=(pers.pflegeart == 2).astype(int))
    ids = np.sort(p.haushalt_id.unique())
    hh_index = np.searchsorted(ids, p.haushalt_id.to_numpy())
    vertretung = p[p.haushaltsvertretung == 1].set_index("haushalt_id").reindex(ids)
    g = p.groupby("haushalt_id")
    h = pd.DataFrame({"haushalt_id": ids,
                      "x": vertretung.x_k.to_numpy(), "y": vertretung.y_k.to_numpy(),
                      "gitter_id": vertretung.gitter_id.to_numpy(), "zone": vertretung.zone.to_numpy(),
                      "alter": vertretung.alter.to_numpy(), "groesse": vertretung.hh_groesse.to_numpy(),
                      "gu": vertretung.gu.to_numpy(), "stockwerk": vertretung.stockwerk.to_numpy(),
                      "digital": g.digital.max().reindex(ids).to_numpy(),
                      "ambulant_personen": g.ambulant.sum().reindex(ids).to_numpy()})
    # Zelle als ganzzahlige Rasterkoordinate (Spalte, Zeile in 100-m-Schritten)
    ecken = np.array([_ecke(k) for k in h.gitter_id], dtype=float)
    h["zx"] = (ecken[:, 0] // 100).astype(np.int64)
    h["zy"] = (ecken[:, 1] // 100).astype(np.int64)
    h["agr10"] = np.minimum(h.alter // 10, 9).astype(int)
    return h, hh_index


# --------------------------------------------------------------------------------------------
# Schichten
# --------------------------------------------------------------------------------------------
def schicht_haus(h, rng):
    """Hausgemeinschaft: Pseudo-Gebäude je 100-m-Zelle (Annahme, siehe netz_annahmen.json)."""
    a = ANNAHMEN["hausgemeinschaft"]
    n = len(h)
    teile = []
    for maske, groesse in [((h.gu == 0) & (h.stockwerk >= 1), a["wohnungen_je_gebaeude"]),
                           (h.gu == 1, a["gu_wohngruppe"])]:
        idx = np.flatnonzero(maske.to_numpy())
        # zufällige Reihenfolge innerhalb der Zelle, dann in Blöcke der festen Größe teilen
        reihenfolge = np.lexsort((rng.random(len(idx)), h.gitter_id.to_numpy()[idx]))
        idx = idx[reihenfolge]
        zelle = h.gitter_id.to_numpy()[idx]
        pos = pd.Series(zelle).groupby(zelle).cumcount().to_numpy()
        _, zcode = np.unique(zelle, return_inverse=True)
        gebaeude = zcode * 10_000 + pos // groesse
        teile.append(sp.coo_matrix((np.ones(len(idx)), (idx, np.unique(gebaeude, return_inverse=True)[1])),
                                   shape=(n, int(np.unique(gebaeude).size))).tocsr())
    i_all, j_all = [], []
    for m in teile:                                            # Mitgliedschaft → Clique je Gebäude
        c = (m @ m.T).tocoo()
        i_all.append(c.row)
        j_all.append(c.col)
    return _symmetrisch(np.concatenate(i_all), np.concatenate(j_all), n, 1.0)


def schicht_nachbarn(h, rng):
    """Nahe Nachbarn: Ziel in eigener oder einer der 8 Nachbarzellen (vektorisiert)."""
    a = ANNAHMEN["nachbarschaft"]
    n = len(h)
    zx, zy = h.zx.to_numpy(), h.zy.to_numpy()
    # Haushalte nach Zelle sortiert; je Zelle Start und Anzahl → zufälliger Haushalt einer Zelle in O(1)
    schluessel = zx * 1_000_000 + zy
    ordnung = np.argsort(schluessel, kind="stable")
    sk = schluessel[ordnung]
    zellen, start, anzahl = np.unique(sk, return_index=True, return_counts=True)
    quelle = _poisson_vorschlaege(rng, np.arange(n), a["vorschlaege_mittel"])
    # Versatz (dx, dy) ∈ {−1, 0, 1}²: eigene Zelle Gewicht 1, jede Nachbarzelle gewicht_nachbarzelle
    versatz = np.array([(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    w = np.where((versatz == 0).all(1), 1.0, a["gewicht_nachbarzelle"])
    wahl = rng.choice(9, size=len(quelle), p=w / w.sum())
    ziel_schl = (zx[quelle] + versatz[wahl, 0]) * 1_000_000 + zy[quelle] + versatz[wahl, 1]
    pos = np.searchsorted(zellen, ziel_schl)
    pos = np.minimum(pos, len(zellen) - 1)
    leer = zellen[pos] != ziel_schl
    pos[leer] = np.searchsorted(zellen, schluessel[quelle[leer]])     # leere Zelle → eigene
    ziel = ordnung[start[pos] + (rng.random(len(quelle)) * anzahl[pos]).astype(np.int64)]
    return _symmetrisch(quelle, ziel, n, a["gewicht"])


def schicht_familie(h, rng, isoliert):
    """Familie in der Stadt: Eltern (20–40 Jahre älter) und Geschwister (± 8 Jahre)."""
    a = ANNAHMEN["familie"]
    n = len(h)
    alter = h.alter.to_numpy()
    kandidat = np.flatnonzero((alter >= 18) & ~isoliert)
    nach_alter = np.argsort(alter[kandidat], kind="stable")
    sortiert = kandidat[nach_alter]
    alt_sortiert = alter[sortiert]
    i_all, j_all = [], []
    for lam, lo, hi in [(a["lambda_eltern"], 20, 40), (a["lambda_geschwister"], -8, 8)]:
        quelle = _poisson_vorschlaege(rng, kandidat, lam)
        von = np.searchsorted(alt_sortiert, alter[quelle] + lo, side="left")
        bis = np.searchsorted(alt_sortiert, alter[quelle] + hi, side="right")
        ok = bis > von
        quelle, von, bis = quelle[ok], von[ok], bis[ok]
        ziel = sortiert[von + (rng.random(len(quelle)) * (bis - von)).astype(np.int64)]
        i_all.append(quelle)
        j_all.append(ziel)
    f = _symmetrisch(np.concatenate(i_all), np.concatenate(j_all), n, a["gewicht"])
    return _deckeln(f, a["max_kanten"], rng)


def schicht_bekannte(h, rng, isoliert):
    """Bekannte: Homophilie nach 10er-Altersgruppe × Distanzabfall (Importance Resampling)."""
    a = ANNAHMEN["bekannte"]
    n = len(h)
    kandidat = np.flatnonzero(~isoliert)
    quelle = _poisson_vorschlaege(rng, kandidat, a["vorschlaege_mittel"])
    k = a["kandidaten"]
    kand = kandidat[rng.integers(0, len(kandidat), size=(len(quelle), k))]
    x, y, ag = h.x.to_numpy(), h.y.to_numpy(), h.agr10.to_numpy()
    d = np.hypot(x[kand] - x[quelle, None], y[kand] - y[quelle, None])
    diff = np.abs(ag[kand] - ag[quelle, None])
    hom = a["homophilie"]
    w = np.select([diff == 0, diff == 1], [hom["gleiche_10er_gruppe"], hom["benachbarte_gruppe"]], hom["sonst"])
    w = w * (d + 100.0) ** (-a["alpha"])
    w[kand == quelle[:, None]] = 0
    kum = np.cumsum(w, axis=1)
    u = rng.random(len(quelle)) * kum[:, -1]
    wahl = (kum < u[:, None]).sum(1)
    ziel = kand[np.arange(len(quelle)), np.minimum(wahl, k - 1)]
    return _symmetrisch(quelle, ziel, n, a["gewicht"])


def abstand_matrix(a, h):
    """Gleiche Struktur wie a, Wert = Luftlinie zwischen den Haushalten in Metern (mind. 1 m,
    damit kein Eintrag 0 wird und die Struktur gleich bleibt)."""
    coo = a.tocoo()
    d = np.hypot(h.x.to_numpy()[coo.row] - h.x.to_numpy()[coo.col],
                 h.y.to_numpy()[coo.row] - h.y.to_numpy()[coo.col])
    m = sp.csr_matrix((np.maximum(d, 1.0).astype(np.float32), (coo.row, coo.col)), shape=a.shape)
    m.sort_indices()
    return m


def schicht_pflegedienste(h, rng):
    """Bipartit Haushalt × Dienst; Dienste = k-Means-Cluster der Klienten-Haushalte."""
    from scipy.cluster.vq import kmeans2
    a = ANNAHMEN["pflegedienste"]
    n = len(h)
    kl = np.flatnonzero(h.ambulant_personen.to_numpy() > 0)
    personen = int(h.ambulant_personen.sum())
    k = max(1, int(np.ceil(personen / a["klienten_je_dienst"])))
    xy = h[["x", "y"]].to_numpy()[kl]
    mitte, zuordnung = kmeans2(xy, k, seed=int(rng.integers(2**31)), minit="++", iter=50)
    # leere Cluster (selten) weglassen und neu nummerieren
    benutzt, zuordnung = np.unique(zuordnung, return_inverse=True)
    mitte = mitte[benutzt]
    p = sp.csr_matrix((np.ones(len(kl), np.float32), (kl, zuordnung)), shape=(n, len(benutzt)))
    dienste = pd.DataFrame({"dienst": np.arange(len(benutzt)), "x": mitte[:, 0].round(1), "y": mitte[:, 1].round(1),
                            "klienten_haushalte": np.bincount(zuordnung),
                            "klienten_personen": np.bincount(zuordnung, weights=h.ambulant_personen.to_numpy()[kl]).astype(int)})
    return p, dienste


def schicht_digital(h, rng):
    """Bipartit Haushalt × Gruppe (eine Gruppe je Zone)."""
    a = ANNAHMEN["digitale_gruppen"]
    n = len(h)
    zone = h.zone.to_numpy()
    g = int(zone.max()) + 1
    mitglied = (h.digital.to_numpy() == 1) & (rng.random(n) < a["p_mitglied"])
    idx = np.flatnonzero(mitglied)
    return sp.csr_matrix((np.ones(len(idx), np.float32), (idx, zone[idx])), shape=(n, g))


# --------------------------------------------------------------------------------------------
# Ganzes Netz
# --------------------------------------------------------------------------------------------
def bauen(pers, replikat, seed="standard"):
    """Alle Schichten für eine Personentabelle (V2-Datei).  Rückgabe: dict wie raum["netz"]."""
    rng = np.random.default_rng([20261219, int(replikat), SEED_NR[seed]])
    h, hh_index = haushalte(pers, replikat, seed)
    iso = ANNAHMEN["isolation"]
    allein = (h.groesse.to_numpy() == 1) & (h.gu.to_numpy() == 0)
    p_iso = np.where(allein & (h.alter.to_numpy() >= 75), iso["p_allein_ab75"],
                     np.where(allein, iso["p_allein_unter75"], iso["p_sonst"]))
    isoliert = rng.random(len(h)) < p_iso
    haus = schicht_haus(h, rng)
    nah = schicht_nachbarn(h, rng)
    f = schicht_familie(h, rng, isoliert)
    b = schicht_bekannte(h, rng, isoliert)
    # Vorrang F > N > B, keine Doppelzählung
    haus = _ohne(haus, f)
    nah = _ohne(_ohne(nah, f), haus)
    n_schicht = (haus + nah).tocsr()
    n_schicht.sort_indices()
    b = _ohne(_ohne(b, f), n_schicht)
    isoliert = isoliert | ((np.diff(f.indptr) == 0) & (np.diff(b.indptr) == 0))   # auch zufällig ohne F/B
    fam = ANNAHMEN["familie"]
    aussen = rng.random(len(h)) < np.where(isoliert, fam["verwandte_ausserhalb_isoliert"], fam["verwandte_ausserhalb"])
    p, dienste = schicht_pflegedienste(h, rng)
    d = schicht_digital(h, rng)
    haus_bin = haus.copy()
    haus_bin.data[:] = 1
    return {"hh": hh_index.astype(np.int32), "haushalt_id": h.haushalt_id.to_numpy(),
            "N": n_schicht, "N_haus": haus_bin.astype(np.float32), "F": f, "B": b,
            "abstand_F": abstand_matrix(f, h), "abstand_B": abstand_matrix(b, h),
            "P": p, "D": d, "verwandte_ausserhalb": aussen, "isoliert": isoliert,
            "dienste": dienste, "n_dienste": int(p.shape[1]), "n_gruppen": int(d.shape[1]),
            "version": ANNAHMEN["version"], "seed_quelle": seed}


def _pfad(replikat, seed):
    vor = "" if seed == "standard" else "ersatz_"
    return NETZ_ORDNER / f"{vor}netz_r{int(replikat):02d}.npz"


def speichern(netz, replikat, seed):
    teile = {}
    for s in HH_SCHICHTEN + BIPARTIT:
        m = netz[s]
        teile.update({f"{s}__data": m.data, f"{s}__indices": m.indices, f"{s}__indptr": m.indptr,
                      f"{s}__shape": np.array(m.shape)})
    for s in ["hh", "haushalt_id", "verwandte_ausserhalb", "isoliert"]:
        teile[s] = netz[s]
    for c in netz["dienste"].columns:
        teile[f"dienste__{c}"] = netz["dienste"][c].to_numpy()
    teile["meta"] = np.array(json.dumps({"version": netz["version"], "seed_quelle": netz["seed_quelle"]}))
    NETZ_ORDNER.mkdir(parents=True, exist_ok=True)
    ziel = _pfad(replikat, seed)
    tmp = ziel.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **teile)
    tmp.replace(ziel)
    return ziel


def lade(replikat=1, seed="standard"):
    """raum["netz"] eines Replikats aus agenten/netz/ (FileNotFoundError, wenn nicht gebaut)."""
    pfad = _pfad(replikat, seed)
    if not pfad.exists():
        raise FileNotFoundError(f"{pfad} fehlt – erst bevoelkerung/netzwerk.py laufen lassen.")
    z = np.load(pfad, allow_pickle=False)
    netz = {}
    for s in HH_SCHICHTEN + BIPARTIT:
        netz[s] = sp.csr_matrix((z[f"{s}__data"], z[f"{s}__indices"], z[f"{s}__indptr"]),
                                shape=tuple(z[f"{s}__shape"]))
    for s in ["hh", "haushalt_id", "verwandte_ausserhalb", "isoliert"]:
        netz[s] = z[s]
    netz["dienste"] = pd.DataFrame({c.split("__")[1]: z[c] for c in z.files if c.startswith("dienste__")})
    meta = json.loads(str(z["meta"]))
    netz.update(meta)
    netz["n_dienste"], netz["n_gruppen"] = netz["P"].shape[1], netz["D"].shape[1]
    if meta["version"] != ANNAHMEN["version"]:
        raise ValueError(f"{pfad}: Netzversion {meta['version']} ≠ {ANNAHMEN['version']} – neu bauen")
    return netz


# --------------------------------------------------------------------------------------------
# Hilfsfunktionen für das ABM (vektorisiert, keine Schleifen)
# --------------------------------------------------------------------------------------------
def haushalt_maske(netz, maske_person):
    """True je Haushalt, wenn mindestens eine Person des Haushalts maske_person erfüllt."""
    hh = netz["hh"]
    return np.bincount(hh, weights=np.asarray(maske_person, float), minlength=len(netz["isoliert"])) > 0


def anteil(netz, schicht, maske_person, gewichtet=True, je_person=True):
    """(Gewichteter) Anteil der Kontakte eines Haushalts in `schicht`, deren Haushalt maske_person
    erfüllt.  Haushalte ohne Kontakt: 0.  H × H-Schichten: A @ x / A @ 1.  Bipartite Schichten
    (P, D): Kontakte = andere Mitglieder derselben Dienste/Gruppen, also (M @ (M.T @ x) − x) /
    (M @ (M.T @ 1) − 1) je Mitgliedschaft (ohne sich selbst).  je_person=True gibt den Wert je
    Person zurück (Wert ihres Haushalts)."""
    x = haushalt_maske(netz, maske_person).astype(float)
    a = netz[schicht]
    if schicht in BIPARTIT:
        m = a.copy()
        m.data[:] = 1
        k = np.asarray(m.sum(1)).ravel()                       # Mitgliedschaften je Haushalt
        zaehler = m @ (m.T @ x) - k * x
        nenner = m @ (m.T @ np.ones(len(x))) - k
    else:
        if not gewichtet:
            a = a.copy()
            a.data[:] = 1
        zaehler = a @ x
        nenner = np.asarray(a.sum(1)).ravel()
    wert = np.divide(zaehler, nenner, out=np.zeros(len(x)), where=nenner > 0)
    return wert[netz["hh"]] if je_person else wert


def isolation_auf_n(netz, faktor):
    """Isolation auch in der Nachbarschaft (Review 2b, P1-b; Schalter n_isoliert in lade_fuer_abm).

    Isolierte Haushalte haben schon keine F- und B-Kanten.  Hier werden zusätzlich die Gewichte
    aller N- und N_haus-Kanten, die einen isolierten Haushalt berühren, mit `faktor` multipliziert:
      1   = Stand bisher (Nachbarschaft unverändert)
      0   = isolierte Haushalte haben auch keine Nachbarschaftskontakte
      0…1 = schwächere Nachbarschaftskontakte (N_haus hat danach Werte < 1 statt 0/1)
    Kanten mit Gewicht 0 werden entfernt (eliminate_zeros), damit die Grade stimmen.
    Gibt ein neues dict zurück; das geladene Netz bleibt unverändert."""
    if faktor == 1:
        return netz
    if not 0 <= faktor <= 1:
        raise ValueError("n_isoliert muss zwischen 0 und 1 liegen")
    neu = dict(netz)
    iso = np.asarray(netz["isoliert"], bool)
    for s in ["N", "N_haus"]:
        coo = netz[s].tocoo()
        f = np.where(iso[coo.row] | iso[coo.col], faktor, 1.0).astype(np.float32)
        m = sp.csr_matrix((coo.data * f, (coo.row, coo.col)), shape=coo.shape)
        m.eliminate_zeros()
        m.sort_indices()
        neu[s] = m
    neu["n_isoliert"] = float(faktor)
    return neu


def n_nach_alter(netz, alter_hh, replikat, seed="standard", variante="flach"):
    """Nachbarschaftsgrad nach Alter abstufen (Review 2b, Punkt P1-b; Schalter n_alter).

    "flach"      Netz wie gebaut (Standard).
    "abgestuft"  NUR SENSITIVITÄT: Jede Nachbarschaftskante AUSSERHALB der Hausgemeinschaft bleibt
                 mit Wahrscheinlichkeit min(f(Alter_i), f(Alter_j)) erhalten; f aus
                 netz_annahmen.json (n_alter.faktoren, Alter der Haushaltsvertretung).
                 Hausgemeinschaft bleibt (man wohnt dort).  Fester Zufallsstrom je Replikat.
    Achtung Literatur: Cornwell, Laumann & Schumm (2008) finden bei 57–85-Jährigen mehr, nicht
    weniger Kontakt mit Nachbarn im höheren Alter (siehe netz_annahmen.json) – darum nicht Standard."""
    if variante == "flach":
        return netz
    if variante != "abgestuft":
        raise ValueError("n_alter muss 'flach' oder 'abgestuft' sein")
    a = ANNAHMEN["n_alter"]
    grenzen = np.array(a["ab_alter"])
    faktor = np.concatenate([[1.0], a["faktoren"]])[np.searchsorted(grenzen, alter_hh, side="right")]
    neu = dict(netz)
    nah = _ohne(netz["N"], netz["N_haus"]).tocoo()              # nur Kanten außerhalb des Hauses
    oben = nah.row < nah.col                                    # jede Kante einmal ziehen
    i, j = nah.row[oben], nah.col[oben]
    rng = np.random.default_rng([20261219, int(replikat), SEED_NR[seed], 7])
    weg = rng.random(len(i)) >= np.minimum(faktor[i], faktor[j])
    entfernen = _symmetrisch(i[weg], j[weg], netz["N"].shape[0])
    neu["N"] = _ohne(netz["N"], entfernen)
    neu["N"].sort_indices()
    neu["n_alter"] = variante
    return neu


def projiziere(netz, schicht):
    """Bipartite Schicht (P oder D) als H × H-Matrix: Haushalte sind verbunden, wenn sie denselben
    Dienst bzw. dieselbe Gruppe teilen (0/1, symmetrisch, ohne Diagonale).  Für den Fall, dass das
    ABM doch H × H braucht; Vorsicht: große Gruppen werden zu großen Cliquen."""
    m = netz[schicht].copy()
    m.data[:] = 1
    a = (m @ m.T).tocsr()
    a.setdiag(0)
    a.eliminate_zeros()
    a.data[:] = 1
    return a.astype(np.float32)


def nullmodell(netz, schicht, seed=0):
    """Konfigurationsmodell: Kanten zufällig neu verdrahten, Gradfolge (fast) erhalten.  Jede Kante
    wird in zwei „Stummel“ zerlegt, die Stummel werden gemischt und paarweise neu verbunden;
    Schleifen und Doppelkanten fallen weg (wenige).  Zeigt, ob nur die Zahl der Kontakte zählt."""
    rng = np.random.default_rng(seed)
    a = netz[schicht]
    coo = sp.triu(a, k=1).tocoo()
    stummel = np.concatenate([coo.row, coo.col])
    rng.shuffle(stummel)
    i, j = stummel[0::2], stummel[1::2]
    return _symmetrisch(i, j, a.shape[0], float(a.data.max(initial=1.0)))


# --------------------------------------------------------------------------------------------
# Kennzahlen (öffentlich, nur Aggregate)
# --------------------------------------------------------------------------------------------
def clustering(a):
    """Mittlerer lokaler Clustering-Koeffizient (Knoten mit Grad ≥ 2)."""
    b = a.copy()
    b.data[:] = 1
    grad = np.diff(b.indptr)
    dreiecke = np.asarray((b @ b).multiply(b).sum(1)).ravel() / 2
    ok = grad >= 2
    return float((2 * dreiecke[ok] / (grad[ok] * (grad[ok] - 1))).mean())


def kennzahlen(netz, pers, replikat, seed):
    """Zeilen für daten/netz_kennzahlen.csv: Grad je Schicht und Gruppe, isoliert, Clustering."""
    from bevoelkerung import gruppen
    g = gruppen(pers)
    hh = netz["hh"]
    grade = {s: np.diff(netz[s].indptr)[hh] for s in ["N", "N_haus", "F", "B"]}
    grade["P_mitglied"] = np.diff(netz["P"].indptr)[hh]
    grade["D_mitglied"] = np.diff(netz["D"].indptr)[hh]
    grade["isoliert"] = netz["isoliert"][hh].astype(float)
    grade["verwandte_ausserhalb"] = netz["verwandte_ausserhalb"][hh].astype(float)
    alle = (grade["N"] + grade["F"] + grade["B"])
    grade["ohne_jeden_kontakt"] = (alle == 0).astype(float)
    agr = pd.cut(pers.alter, [-1, 17, 29, 49, 64, 74, 84, 200],
                 labels=["0–17", "18–29", "30–49", "50–64", "65–74", "75–84", "85+"]).astype(str)
    zeilen = []
    teilgruppen = {"stadt": np.ones(len(pers), bool)}
    teilgruppen.update({k.upper() if k != "mitte" else "Mitte": g[k].to_numpy() == 1
                        for k in ["g1", "g2", "g3", "g4", "mitte"]})
    teilgruppen.update({f"Alter {a}": (agr == a).to_numpy() for a in sorted(agr.unique())})
    for name, m in teilgruppen.items():
        z = {"seed": seed, "replikat": replikat, "gruppe": name, "personen": int(m.sum())}
        z.update({f"{k}": float(v[m].mean()) for k, v in grade.items()})
        zeilen.append(z)
    ges = {"seed": seed, "replikat": replikat, "haushalte": len(netz["isoliert"]),
           "dienste": netz["n_dienste"], "gruppen": netz["n_gruppen"]}
    for s in ["N", "N_haus", "F", "B"]:
        ges[f"kanten_{s}"] = int(netz[s].nnz // 2)
        ges[f"grad_hh_{s}"] = float(np.diff(netz[s].indptr).mean())
        ges[f"clustering_{s}"] = clustering(netz[s])
    ges["clustering_NFB"] = clustering(netz["N"] + netz["F"] + netz["B"])
    ges["anteil_isoliert_hh"] = float(netz["isoliert"].mean())
    ges["anteil_N_gleiche_zelle"] = _anteil_gleiche_zelle(netz["N"], pers, hh)
    ges["anteil_B_gleiche_zelle"] = _anteil_gleiche_zelle(netz["B"], pers, hh)
    ges["median_abstand_F_m"] = float(np.median(netz["abstand_F"].data)) if netz["abstand_F"].nnz else np.nan
    ges["median_abstand_B_m"] = float(np.median(netz["abstand_B"].data)) if netz["abstand_B"].nnz else np.nan
    ges["anteil_B_zu_fuss"] = float((netz["abstand_B"].data <= ANNAHMEN["kanal_zu_fuss_bis_m"]).mean())
    ges["anteil_F_zu_fuss"] = float((netz["abstand_F"].data <= ANNAHMEN["kanal_zu_fuss_bis_m"]).mean())
    return zeilen, ges


def _anteil_gleiche_zelle(a, pers, hh):
    zelle_hh = np.empty(len(np.unique(hh)), dtype=object)
    zelle_hh[hh] = pers.gitter_id.to_numpy()
    coo = a.tocoo()
    return float((zelle_hh[coo.row] == zelle_hh[coo.col]).mean()) if coo.nnz else np.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replikate", type=int, default=20)
    ap.add_argument("--seed", choices=["standard", "ersatz", "beide"], default="beide")
    a = ap.parse_args()
    from bevoelkerung import lade_bevoelkerung
    seeds = ["standard", "ersatz"] if a.seed == "beide" else [a.seed]
    gruppen_zeilen, gesamt = [], []
    t0 = time.time()
    for seed in seeds:
        for r in range(1, a.replikate + 1):
            t = time.time()
            pers = lade_bevoelkerung(r, seed, merkmale="v2")
            netz = bauen(pers, r, seed)
            speichern(netz, r, seed)
            t_bau = time.time() - t
            z, ges = kennzahlen(netz, pers, r, seed)
            ges["sekunden_bauen"] = round(t_bau, 2)
            gruppen_zeilen += z
            gesamt.append(ges)
            print(f"  {seed:8s} r{r:02d}: Kanten N {ges['kanten_N']} F {ges['kanten_F']} B {ges['kanten_B']}, "
                  f"Grad HH N {ges['grad_hh_N']:.2f} F {ges['grad_hh_F']:.2f} B {ges['grad_hh_B']:.2f}, "
                  f"isoliert {ges['anteil_isoliert_hh']:.1%}, Dienste {ges['dienste']} ({t_bau:.1f} s)", flush=True)
    pd.DataFrame(gesamt).round(4).to_csv(DATEN / "netz_kennzahlen.csv", index=False)
    pd.DataFrame(gruppen_zeilen).round(4).to_csv(DATEN / "netz_kennzahlen_gruppen.csv", index=False)
    print(f"Fertig: {len(gesamt)} Netze in {time.time() - t0:.0f} s → {NETZ_ORDNER}")


if __name__ == "__main__":
    main()
