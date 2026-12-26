"""
ST. AUGUSTIN – SCHRITT 2: Das agentenbasierte Modell auf der echten Karte
==========================================================================

Seit Nachtrag 10 (17.12.2026) rechnet die Karte mit DEMSELBEN Modell wie abm.py: Sie ruft
abm.simuliere() direkt auf, statt die Verhaltensschleife nachzubauen. Jede Änderung an abm.py
kommt damit automatisch auch auf der Karte an. Die alten Fassungen mit eigener Schleifen-Kopie
liegen in _archiv/vor_nachtrag9_F/.

Was ist hier räumlich?
                         abm.py (abstrakt)                  Karte (räumlich verankert)
  Wer lebt hier?         2.500 gezogene Befragte             synthetische Bevölkerung 1:1 (56.060
                                                             Menschen, bevoelkerung/), je 100-m-Zelle
  Wer sind Nachbarn?     8 Nachbarzellen (Gitter)            die 8 nächsten Menschen (bevoelkerung.py)
  Mobilfunkmasten        10 × 10 Gitterzellen je Mast        je 1-km-Zensuszelle ein Mast (schematisch)
  Kapazitäten            je 2.500 Ew.                        × einwohner_faktor = 56.060 / 2.500
  Wohin genau?           –                                   echte Einrichtungen aus OpenStreetMap

Das Verhalten (PADM-Kette, PMT-Bewertung, Hazardmodell, Zielwahl, Warteschlangen je Service,
Notstrom, Wasser, Bargeld, Akutfälle …) steckt komplett in abm.simuliere(). Die Karte bekommt von
dort je Stunde und Mensch den Zustand und das Ziel (Einkaufen, Tanken, …) zurück.

NEU hier ist nur ein Schritt DANACH: Welche konkrete Einrichtung? Wer in der Schlange für einen
Service steht, wird einer Einrichtung dieses Services zugeordnet, mit dem Gravitationsmodell
(Huff): P(Einrichtung j) ∝ Anziehung_j · exp(−Weg / 1 km) über das OSM-Straßennetz, nur unter
Orten, die gerade Strom haben. Wer schon an einem Ort steht, bleibt dort. Daraus folgt die Last
je Ort. Wichtig: Die Schlangen selbst rechnet abm.py je Service in EINEM Topf. Die Last je Ort ist
deshalb eine nachgelagerte Auswertung („Wo würde es sich stauen?“), keine Rückkopplung: Niemand
weicht auf der Karte einem vollen Laden aus. Die frühere Fassung mit getrennten Schlangen je Ort
(Pooling-Befund: getrennte Schlangen brauchen grob 10–20 % mehr Kapazität) liegt im Archiv.

Datenschutz: Die synthetische Bevölkerung beruht auf dem Mikrozensus-Campus-File. In der Karte
stehen deshalb NUR Zählwerte je 100-m-Zelle und Stunde (wie viele zuhause, in der Schlange an
Ort X, …). Die Punkte streut der Browser zufällig in die Zelle; ein Punkt ist kein Haushalt.

Gesetzte Annahmen dieses Schritts (RAUM_ANNAHMEN, alle „eigene Annahme“):
  - Anziehung und Kapazitätsanteil je Typ: Apotheke 2, Arztpraxis 1, Krankenhaus 6, sonst 1.
    Wir kennen weder Ladenfläche noch Personal. Die GESAMTkapazität je Service kommt aus abm.py.
  - KAT-Leuchttürme: alle 6 gleich. 13 je 2.500 Ew. × 22,4 = 291/h, also rund 48/h je Leuchtturm
    = 4 Kräfte × 12 Anliegen je Stunde (Herleitung von C in daten/szenario.json, abm_annahmen.
    kapazitaet). Nach der Warnung × 2 (warnung_kapazitaet), in S6/S8 nicht.
  - Notstrom je Ort: Je Service bekommen round(Anteil × Zahl der Orte) Orte Notstrom, mindestens
    einer, wenn der Anteil > 0 ist (sonst gäbe es auf der Karte keine offene Tankstelle, obwohl
    abm.py eine kleine Kapazität hat). Das Krankenhaus hat immer Notstrom (Pflicht für Kliniken).
    Ohne Notstrom arbeitet ein Ort mit rest_ohne_strom; ist das 0 (Zapfsäulen), ist er dunkel.
    Nach notstrom_stunden ist der Diesel leer, außer bei Services mit diesel_nachschub.
  - Wahl: Fußweg, mit Auto Fahrweg; zum Tanken immer Fahrweg; Distanz-Skala 1 km.
  - Die Gemeinde ist geschlossen: niemand kauft in Siegburg oder Bonn ein (Randeffekt).

ALLE VERHALTENSDATEN SIND SIMULIERT. Echt sind nur Orte (OSM) und Einwohnerzahlen (Zensus 2022).

Erzeugt:
  st_augustin/daten/simulation.json              – Szenarien S1–S10 für die Karte (03 liest sie)
  st_augustin/ergebnisse/szenarien_monte_carlo.csv – Kennzahlen aus mehreren Läufen je Szenario

Aufruf:  .venv/bin/python st_augustin/02_simulation_raeumlich.py      (Laufzeit ca. 6 Minuten)
"""
import base64
import gzip
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).parent
PROJEKT = ORDNER.parent
sys.path.insert(0, str(PROJEKT))                     # "import abm"
sys.path.insert(0, str(PROJEKT / "bevoelkerung"))     # "import bevoelkerung"
import abm                                            # noqa: E402  (nur aufrufen, nicht ändern)
from abm import (SCHLANGE, UNTERWEGS, gekippt, kipp_stunde,  # noqa: E402
                 oeffnungsfaktor, services_mit_kapazitaet, szenario_zusammenbauen, szenarien_laden)
from bevoelkerung import lade_fuer_abm               # noqa: E402

CODE_ORT = 6    # Zustandscodes ab 6 tragen den Ort: 6 + 2·Einrichtung (+1 = gerade bedient)

AUS = ORDNER / "daten"
ERG = ORDNER / "ergebnisse"
ERG.mkdir(exist_ok=True)

RAUM_ANNAHMEN = {
    "einwohner_je_agent": 1,       # seit Nachtrag 10: 1 Punkt = 1 Mensch (synthetische Bevölkerung)
    "nachbarn_k": 8,               # so viele nächste Menschen "sieht" man (wie Moore: 8)
    "distanz_skala_m": 1000,       # Gravitationsmodell: exp(-d / 1000 m)
    "funkzelle_m": 1000,           # Größe der 1-km-Zensuszellen (V1: ein schematischer Mast je Zelle)
    # Seit Paket 2a (18.12.2026): Mobilfunkmasten aus bevoelkerung/masten.py, EINE Quelle für ABM
    # und Karte. "emf_1km" = echte Standorte aus der EMF-Datenbank der Bundesnetzagentur, gezählt
    # je 1-km-Zelle (22 Modellmasten am Zellmittelpunkt, öffentlich). "schematisch" = V1 (38).
    # Die Punktliste ("emf_punkte", 40 einzelne Standorte; mit --nur-belegt 31) ist CC BY-ND und
    # bleibt INTERN: Sie geht nur mit --intern, dann schreibt das Skript *_intern-Dateien, die
    # gitignored sind (st_augustin/.gitignore) und nie veröffentlicht werden.
    # Umschalten per Kommandozeile: --masten schematisch | emf_1km | emf_punkte --intern
    "mast_quelle": "emf_1km",
    "mast_nur_belegt": False,
    "kapazitaet_bezug": 2500,      # die Kapazitäten in abm.py gelten für 2.500 Einwohner
    # Kapazitäts- und Anziehungsgewicht je Typ (GESETZT, nicht erhoben). Nur apotheke_arzt hat
    # mehrere Typen: Apotheke (Abgabe ohne Termin) 2, Praxis 1, Krankenhaus (Notaufnahme) 6.
    "kapazitaet_gewicht_art": {"Apotheke": 2.0, "Arztpraxis": 1.0, "Krankenhaus": 6.0},
    "immer_notstrom_art": ["Krankenhaus"],
    "replikat": 1,                 # welche der 20 synthetischen Bevölkerungen (bevoelkerung/agenten)
}

# --- Szenarien ---------------------------------------------------------------------------
# V1 (bis 20.12.2026): die Szenario-Leiter R0, B1–B4, C1–C3, D1–D4, X1 aus daten/szenario.json.
# Nur noch mit --v1 (und für den Mast-Vergleich aus Paket 2a, der auf V1-R0 gerechnet wurde).
SZENARIEN_V1 = {sid: {"titel": f"{sid} · {e['name']}", "kontext": e["kontext"], "sz": e["abm"]}
                for sid, e in szenarien_laden().items()}
SZENARIEN = SZENARIEN_V1     # wird in main() für V2 ersetzt

# V2 (Standard seit 20.12.2026): Zellen von Design A (Modell Version 2), genau wie im Hauptlauf
# über abm.zelle_szenario() mit der V2-Basis aus daten/szenario.json. Gezeigt wird die Leiter
# (jede Stufe schaltet einen Stressor mehr dazu; F bleibt auf Stufe 0 wie im Web-Export) und
# Modul B (Vorsorge) auf "alles an". Namen wie im Web-Export und im Betrachter der Website.
FAKTOREN_LEITER = "KWHNMAS"
LEITER_V2 = ["0000000", "1000000", "1100000", "1100100", "1110100", "1111100", "1111110", "1111111"]
VORSORGE_V2 = [0.30, 0.50, 0.80, 1.00]


def zell_code(stufen):
    """{"K": 1, "W": 0, …} -> "K1W0H0N0M0A0S0" (Reihenfolge K W H N M A S)."""
    return "".join(f"{f}{stufen.get(f, 0)}" for f in FAKTOREN_LEITER)


def szenarien_v2():
    """{Zellcode: {titel, kontext, sz}} für die Karte (Modell Version 2)."""
    faktoren, basis = abm.faktoren_laden()
    roh = json.loads((PROJEKT / "daten" / "szenario.json").read_text())["faktoren_v2"]
    out = {}
    for bits in LEITER_V2:
        stufen = {f: int(b) for f, b in zip(FAKTOREN_LEITER, bits)}
        an = [f for f, b in stufen.items() if b]
        texte = [f"{roh[f]['name']}: {roh[f]['stufen'][1]['text']}" for f in an]
        out[zell_code(stufen)] = {
            "titel": f"{zell_code(stufen)} · " + (" + ".join(an) if an else "nur Stromausfall"),
            "kontext": "Modell Version 2, Design A. " + ("; ".join(texte) if texte else
                                                         "Nur Stromausfall (alle Faktoren auf Stufe 0)."),
            "sz": abm.zelle_szenario(stufen, faktoren, basis)}
    alles = zell_code({f: 1 for f in FAKTOREN_LEITER})
    for a in VORSORGE_V2:
        out[f"{alles}_vorsorge{int(a * 100):03d}"] = {
            "titel": f"alles an + {int(a * 100)} % Vorsorge",
            "kontext": f"Wie {alles}, dazu Modul B: {int(a * 100)} % der Haushalte haben nach BBK-Ratgeber "
                       "vorgesorgt (10 Tage Essen und Wasser, Batterieradio).",
            "sz": {**out[alles]["sz"], "modul_b_alpha": a}}
    return out
MIN_STUNDEN = 3                    # Ort überlastet: ≥ 3 h am Stück über Kapazität (wie abm)
LAEUFE = 10                        # Monte-Carlo-Läufe je Szenario (mit 56.060 Agenten streut ein
                                   # Lauf kaum; Nachtrag 10, Abschnitt 8: SD sinkt wie 1/√n)


# ---------------------------------------------------------------------------
# Raum: Zellen, Masten, Wahlmodell
# ---------------------------------------------------------------------------
def zelle_aus_id(gitter_id, groesse):
    """'CRS3035RES100mN3074700E4124900' -> Mittelpunkt (x, y) in Metern (EPSG:3035)."""
    rest = gitter_id.split("mN")[1]              # '3074700E4124900'
    n, e = (int(t) for t in rest.split("E"))
    return e + groesse / 2, n + groesse / 2


def baue_raum(geo, wege, agenten, aktionen):
    """Ordnet jeden Menschen seiner 100-m-Zelle in geodaten.json zu (für Wege und Karte) und
    bereitet das Wahlmodell vor: je Service und Zelle die Huff-Wahrscheinlichkeiten über die
    Einrichtungen (zu Fuß und mit Auto)."""
    einr = geo["einrichtungen"]
    zxy = np.array([[x, y] for x, y, _ in geo["zellen"]], float)
    index = {(int(x), int(y)): z for z, (x, y) in enumerate(zxy)}
    eindeutig, rueck = np.unique(agenten["gitter_id"].to_numpy(), return_inverse=True)
    zell_von_id = []
    for g in eindeutig:
        x, y = zelle_aus_id(g, 100)
        z = index.get((int(x), int(y)))
        if z is None:                       # Zelle fehlt in geodaten: nächste Zelle nehmen
            z = int(np.argmin((zxy[:, 0] - x) ** 2 + (zxy[:, 1] - y) ** 2))
        zell_von_id.append(z)
    zelle = np.array(zell_von_id)[rueck]

    skala = RAUM_ANNAHMEN["distanz_skala_m"]
    D_fuss, D_auto = np.array(wege["fuss"], float), np.array(wege["auto"], float)
    gewicht = np.array([RAUM_ANNAHMEN["kapazitaet_gewicht_art"].get(e["art"], 1.0) for e in einr])

    def wahrscheinlichkeit(D, anziehung):
        """Huff: Gewicht = Anziehung × exp(−Weg/Skala), je Zelle normiert."""
        w = anziehung[None, :] * np.exp(-(D - D.min(1, keepdims=True)) / skala)
        return w / w.sum(1, keepdims=True)

    wahl = {}
    anteil_auto = float((agenten["auto"] == 1).mean())
    for a in aktionen:
        js = np.flatnonzero([e["service"] == a for e in einr])
        if len(js) == 0:                    # gebiet_verlassen: kein Ort im Gebiet
            continue
        p_auto = wahrscheinlichkeit(D_auto[:, js], gewicht[js])
        p_fuss = p_auto if a == "tanken" else wahrscheinlichkeit(D_fuss[:, js], gewicht[js])
        # Erwartete Nachfrage je Ort (für die Kontrollrechnung "Kapazität nach Bedarf verteilt")
        p_mittel = anteil_auto * p_auto + (1 - anteil_auto) * p_fuss
        erwartung = np.bincount(zelle, minlength=len(zxy)) @ p_mittel
        wahl[a] = (js, p_fuss, p_auto, erwartung)

    return {"zelle": zelle, "wahl": wahl, "gewicht": gewicht,
            "service_e": np.array([e["service"] for e in einr]),
            "art_e": np.array([e["art"] for e in einr]),
            "zellen_ew": np.bincount(zelle, minlength=len(zxy))}


# ---------------------------------------------------------------------------
# Strom und Kapazität je Ort (gleiche Größen wie abm.py, auf Orte verteilt)
# ---------------------------------------------------------------------------
def notstrom_orte(sz, raum, rng):
    """Welche Orte haben Notstrom? Je Service round(Anteil × Zahl der Orte), mindestens einer,
    wenn der Anteil > 0 ist; Krankenhaus immer (siehe Kopf der Datei)."""
    service_e, art_e = raum["service_e"], raum["art_e"]
    notstrom = np.isin(art_e, RAUM_ANNAHMEN["immer_notstrom_art"])
    for a, anteil in sz["notstrom_anteil"].items():
        js = np.flatnonzero((service_e == a) & ~notstrom)
        if len(js) == 0 or anteil <= 0:
            continue
        k = min(len(js), max(1, round(anteil * len(js))))
        notstrom[rng.choice(js, k, replace=False)] = True
    return notstrom


def stromfaktor_orte(sz, raum, notstrom, h):
    """Stromfaktor je Ort in Stunde h: Notstrom voll (solange Diesel da ist oder nachgetankt
    wird), sonst rest_ohne_strom des Services (0 = dunkel)."""
    service_e = raum["service_e"]
    diesel = sz["notstrom_stunden"] is None or h <= sz["notstrom_stunden"]
    nachschub = np.isin(service_e, sz.get("diesel_nachschub", []))
    rest = np.array([sz["rest_ohne_strom"].get(a, 1.0) for a in service_e])
    return np.where(notstrom & (diesel | nachschub), 1.0, rest)


def kapazitaet_orte(sz, raum, services, verteilung="gleich"):
    """Nennkapazität je Ort (Menschen pro Stunde bei vollem Strom): Kapazität des Services aus
    abm.py × einwohner_faktor, verteilt nach Typgewicht ("gleich") oder nach erwarteter
    Nachfrage ("bedarfsgerecht", Kontrollrechnung)."""
    kap = np.zeros(len(raum["service_e"]))
    for a in services:
        js, _, _, erwartung = raum["wahl"][a]
        gesamt = sz["kapazitaet"][a] * sz["einwohner_faktor"]
        w = erwartung if verteilung == "bedarfsgerecht" else raum["gewicht"][js]
        kap[js] = gesamt * w / w.sum()
    return kap


# ---------------------------------------------------------------------------
# Ein Lauf: abm.simuliere + Zuordnung zu Einrichtungen
# ---------------------------------------------------------------------------
def lauf(param, agenten, raum_abm, raum, szenario, seed, aufzeichnen=False):
    """Ruft abm.simuliere() mit der synthetischen Bevölkerung auf und ordnet danach jeden
    Wartenden einer Einrichtung zu. Gibt Stundentabelle, Last je Ort und (optional) die
    Zählwerte je Zelle für die Karte zurück."""
    services = services_mit_kapazitaet(param)
    aktionen = param["aktionen"]
    over = dict(szenario or {})
    over["einwohner_faktor"] = len(agenten) / RAUM_ANNAHMEN["kapazitaet_bezug"]
    sz = szenario_zusammenbauen(over)
    df, z = abm.simuliere(param, None, over, seed=seed, zustaende=True, raum=raum_abm, agenten=agenten)

    rng = np.random.default_rng(seed + 10_000)
    notstrom = notstrom_orte(sz, raum, rng)
    kap_gleich = kapazitaet_orte(sz, raum, services, "gleich")
    kap_bedarf = kapazitaet_orte(sz, raum, services, "bedarfsgerecht")
    n, F = len(agenten), len(raum["service_e"])
    auto = agenten["auto"].to_numpy() == 1
    zelle = raum["zelle"]
    ort = np.full(n, -1)
    H = len(df)
    nf_e = np.zeros((H, F), int)
    last_e = np.zeros((H, F))
    last_bedarf_e = np.zeros((H, F))
    dunkel_ab = np.zeros(F, int)
    zaehl = []                              # je Stunde: Zählwerte (Zelle, Code, Anzahl)
    i_service = {aktionen.index(a): a for a in services}

    for h in range(1, H + 1):
        zust, ziel = z["zustand"][h - 1], z["ziel"][h - 1]
        faktor = stromfaktor_orte(sz, raum, notstrom, h)
        dunkel = faktor <= 0
        dunkel_ab[(dunkel_ab == 0) & dunkel] = h
        draussen = ((zust == SCHLANGE) | (zust == UNTERWEGS)) & np.isin(ziel, list(i_service))
        alt = ort.copy()
        ort[:] = -1
        for i_a, a in i_service.items():
            js, p_fuss, p_auto, _ = raum["wahl"][a]
            wer = np.flatnonzero(draussen & (ziel == i_a))
            if len(wer) == 0:
                continue
            # Wer schon an einem (noch hellen) Ort dieses Services steht, bleibt dort
            bleibt = np.isin(alt[wer], js)
            bleibt[bleibt] = ~dunkel[alt[wer][bleibt]]
            ort[wer[bleibt]] = alt[wer[bleibt]]
            neu = wer[~bleibt]
            if len(neu):
                p = np.where(auto[neu, None], p_auto[zelle[neu]], p_fuss[zelle[neu]]) * ~dunkel[js][None, :]
                summe = p.sum(1, keepdims=True)
                p = np.where(summe > 0, p / np.where(summe > 0, summe, 1), 1 / len(js))
                nr = (rng.random((len(neu), 1)) > p.cumsum(1)).sum(1)
                ort[neu] = js[np.minimum(nr, len(js) - 1)]
            # Last je Ort: Kritikalität des Services (abm) × Nachfrageanteil / Kapazitätsanteil.
            # So passt das Mittel zu abm.py; ein Ort mit mehr Andrang als Kapazität liegt darüber.
            K = float(df[f"kritikalitaet_{a}"].iloc[h - 1])
            zahl = np.bincount(ort[wer], minlength=F)[js]
            nf_e[h - 1, js] = zahl
            for kap, ziel_last in ((kap_gleich, last_e), (kap_bedarf, last_bedarf_e)):
                kap_h = kap[js] * faktor[js]
                if kap_h.sum() > 0 and zahl.sum() > 0:
                    anteil_kap = kap_h / kap_h.sum()
                    ziel_last[h - 1, js] = np.where(kap_h > 0, K * (zahl / zahl.sum())
                                                    / np.maximum(anteil_kap, 1e-9), 0.0)
        if aufzeichnen:
            code = zust.astype(np.int32)
            an = ort >= 0
            code[an] = CODE_ORT + 2 * ort[an] + (zust[an] == UNTERWEGS)
            schluessel, anzahl = np.unique(zelle * 256 + code, return_counts=True)
            zaehl.append(np.column_stack([schluessel // 256, schluessel % 256, anzahl]).astype(np.uint16))
    # Mast-Zustand je Stunde. Seit Nachtrag 11 (Netzkurve "berlin_aggregate") können Masten
    # wieder angehen (Netz kehrt gestuft zurück). Deshalb je Stunde ein Text aus 0/1 je Mast.
    mast_an = np.array(z["mast_an"])
    mast_h = ["".join("1" if x else "0" for x in zeile) for zeile in mast_an]
    # Ausfallstunde je Mast (erste Stunde, in der er aus ist; 10.000 = nie), nur noch zur Info
    tot = ~mast_an
    ausfall = np.where(tot.any(0), tot.argmax(0) + 1, 10_000)
    return {"verlauf": df, "n": n, "nf_e": nf_e, "last_e": last_e, "last_bedarf_e": last_bedarf_e,
            "dunkel_ab_e": dunkel_ab, "zaehl": zaehl, "ausfall_mast": ausfall, "mast_h": mast_h,
            "kap_e": kap_gleich, "service_e": raum["service_e"]}


def laengste_serie(maske):
    """Längste Folge von True-Werten hintereinander."""
    best = lauf_ = 0
    for m in maske:
        lauf_ = lauf_ + 1 if m else 0
        best = max(best, lauf_)
    return best


def kennzahlen(erg):
    """Kennzahlen eines Laufs. "kippt" wie abm.py: die Anlaufstelle (alle KAT-Leuchttürme
    zusammen) ist ≥ 3 h am Stück überlastet. Seit Nachtrag 10 dazu die Versorgungsmaße:
    Versorgungsgrad (Mittel) und Anteil, der ≥ 12 h am Stück ohne Essen oder Wasser war.
    Räumlich: wie viele einzelne Orte ≥ 3 h am Stück über Kapazität liegen (Kapazität nach Typ
    verteilt, und zum Vergleich nach erwarteter Nachfrage).

    Problem dieses Maßes: Läden ohne Notstrom haben fast keine Kapazität, jede Nachfrage
    überlastet sie. Deshalb sind in JEDEM Szenario 63 von 78 Orten betroffen (gesättigt).
    Trennscharf ist, WIE VIEL Warten an überlasteten Orten anfällt:
      wartestunden_ueberlastet – Personenstunden in Schlangen an Orten mit Last > 1,
                                 geteilt durch die Einwohnerzahl (Stunden je Einwohner in 72 h)
      ortstunden_ueberlastet   – Summe der Stunden, in denen ein Ort über Kapazität liegt"""
    v = erg["verlauf"]

    def ueberlastet(L):
        return np.array([laengste_serie(L[:, j] > 1) >= MIN_STUNDEN for j in range(L.shape[1])])
    ue, ue_b = ueberlastet(erg["last_e"]), ueberlastet(erg["last_bedarf_e"])
    s = erg["service_e"]
    ks = kipp_stunde(v)
    return {"kippt": gekippt(v), "kipp_stunde": np.nan if ks is None else ks,
            "versorgungsgrad_mittel": float(v.versorgungsgrad.mean()),
            "versorgungsverlust_h": float((1 - v.versorgungsgrad).sum()),
            "je_luecke_lang": float(v.je_luecke_lang.iloc[-1]),
            "anlauf_K_max": float(v.kritikalitaet_anlaufstelle.max()),
            "abgereist": float(v.anteil_abgereist.iloc[-1]),
            "wartestunden_ueberlastet":
                float((erg["nf_e"] * (erg["last_e"] > 1)).sum() / erg["n"]),
            "ortstunden_ueberlastet": int((erg["last_e"] > 1).sum()),
            "orte_ueberlastet": int(ue.sum()),
            "orte_ueberlastet_bedarf": int(ue_b.sum()),
            "supermaerkte_ueberlastet": int(ue[s == "einkaufen"].sum()),
            "leuchttuerme_ueberlastet": int(ue[s == "anlaufstelle"].sum()),
            "netz_24h": float(v.anteil_netz.iloc[23])}


def packe(arr, typ):
    """Zahlen -> Bytes -> gzip -> Base64-Text (der Browser entpackt mit DecompressionStream)."""
    return base64.b64encode(gzip.compress(np.ascontiguousarray(arr, dtype=typ).tobytes(), 9)).decode()


def ohne_nan(d):
    """NaN (z. B. Kippstunde, wenn nie gekippt) -> None, damit das JSON gültig bleibt."""
    return {k: (None if isinstance(x, float) and np.isnan(x) else x) for k, x in d.items()}


def masten_vergleich(param, geo, wege, aktionen, intern=False):
    """Mast-Sensitivität (Paket 2a): R0 mit 38 schematischen gegen 22 EMF-Masten, je LAEUFE Läufe
    mit denselben Seeds. Gleiche Bevölkerung, nur die Masten und die Zuordnung unterscheiden sich.
    -> ergebnisse/masten_vergleich_karte.csv (nur Kennzahlen, keine Standorte)."""
    # Mit --intern zusätzlich die einzelnen Standorte (40 wahrscheinliche, 31 belegte). Die
    # Ergebnisse sind nur Kennzahlen, landen aber trotzdem in *_intern.csv (gitignored).
    varianten = [("schematisch", False), ("emf_1km", False)]
    if intern:
        varianten += [("emf_punkte", False), ("emf_punkte", True)]
    zeilen = []
    for quelle, belegt in varianten:
        ag, ra = lade_fuer_abm(RAUM_ANNAHMEN["replikat"], k=RAUM_ANNAHMEN["nachbarn_k"], mast_quelle=quelle,
                               mast_nur_belegt=belegt)
        name = quelle + ("_belegt" if belegt else "")
        raum = baue_raum(geo, wege, ag, aktionen)
        je_mast = np.bincount(ra["mast"], minlength=ra["mast_anzahl"])
        for i in range(LAEUFE):
            erg = lauf(param, ag, ra, raum, SZENARIEN_V1["R0"]["sz"], seed=100 + i)
            v = erg["verlauf"]
            zeilen.append({"mast_quelle": name, "masten": ra["mast_anzahl"],
                           "menschen_je_mast_median": float(np.median(je_mast[je_mast > 0])),
                           "netz_1h": float(v.anteil_netz.iloc[0]), "netz_24h": float(v.anteil_netz.iloc[23]),
                           "netz_mittel": float(v.anteil_netz.mean()),
                           "gewarnt_24h": float(v.anteil_gewarnt.iloc[23]),
                           **kennzahlen(erg)})
        print(f"  Masten {name}: fertig")
    t = pd.DataFrame(zeilen)
    zus = t.drop(columns="lauf", errors="ignore").groupby("mast_quelle", sort=False).mean(numeric_only=True)
    # gepaarte Differenz (gleiche Seeds) mit 95-%-Intervall über die Läufe
    a = t[t.mast_quelle == "schematisch"].reset_index(drop=True)
    diff = {}
    for name in t.mast_quelle.unique()[1:]:
        b = t[t.mast_quelle == name].reset_index(drop=True)
        for c in ("netz_24h", "netz_mittel", "gewarnt_24h", "versorgungsgrad_mittel", "je_luecke_lang",
                  "wartestunden_ueberlastet", "abgereist"):
            d = b[c] - a[c]
            h = 1.96 * d.std(ddof=1) / np.sqrt(len(d))
            diff[(name, c)] = f"{d.mean():+.4f} [{d.mean() - h:+.4f}; {d.mean() + h:+.4f}]"
    endung = "_intern" if intern else ""
    zus.round(4).to_csv(ERG / f"masten_vergleich_karte{endung}.csv")
    pd.Series(diff, name="Variante minus schematisch (95-%-KI)").to_csv(ERG / f"masten_vergleich_differenz{endung}.csv")
    print(zus.round(3).T.to_string()); print(pd.Series(diff).to_string())


def main():
    global SZENARIEN, LAEUFE
    t0 = time.time()
    param = json.loads((PROJEKT / "daten" / "parameter.json").read_text())
    aktionen = param["aktionen"]
    services = services_mit_kapazitaet(param)
    geo = json.loads((AUS / "geodaten.json").read_text())
    wege = json.loads((AUS / "wege.json").read_text())
    if "--masten" in sys.argv:
        RAUM_ANNAHMEN["mast_quelle"] = sys.argv[sys.argv.index("--masten") + 1]
    RAUM_ANNAHMEN["mast_nur_belegt"] = "--nur-belegt" in sys.argv
    intern = "--intern" in sys.argv
    if RAUM_ANNAHMEN["mast_quelle"] == "emf_punkte" and not intern:
        raise SystemExit("emf_punkte (Punktliste, CC BY-ND) nur mit --intern: nie in die öffentliche Karte")
    endung = "_intern" if intern else ""
    # Modell: V2 ist Standard (Design A, V2-Bevölkerung wie im Hauptlauf). --v1 rechnet wie bis
    # 20.12.2026 (V1-Leiter, V1-Merkmale) und schreibt *_v1-Dateien, die alte Karte bleibt so erhalten.
    v1 = "--v1" in sys.argv or "--masten-vergleich" in sys.argv or intern
    if v1:
        bev = {"mast_quelle": RAUM_ANNAHMEN["mast_quelle"], "mast_nur_belegt": RAUM_ANNAHMEN["mast_nur_belegt"]}
        endung += "_v1" if "--v1" in sys.argv else ""
    else:
        _, basis = abm.faktoren_laden()
        bev = dict(basis["bevoelkerung"])          # merkmale v2, koordinaten zelle, emf_1km, netz …
        RAUM_ANNAHMEN["mast_quelle"] = bev["mast_quelle"]
        RAUM_ANNAHMEN["modell"] = "v2"
        RAUM_ANNAHMEN["bevoelkerung_v2"] = bev
        SZENARIEN = szenarien_v2()
        if "--rauch" in sys.argv:                  # Rauchtest: 2 Szenarien × 2 Läufe, eigene Dateien
            SZENARIEN = {k: SZENARIEN[k] for k in list(SZENARIEN)[:1] + list(SZENARIEN)[-1:]}
            LAEUFE = 2
            endung += "_rauchtest"
    # Ohne Campus-File gibt es nur die Bevölkerung aus dem Ersatz-Seed (wie abm.bevoelkerung_laden)
    try:
        agenten, raum_abm = lade_fuer_abm(RAUM_ANNAHMEN["replikat"], k=RAUM_ANNAHMEN["nachbarn_k"], **bev)
    except FileNotFoundError:
        print("Kein Campus-File-Replikat gefunden: Es rechnet der Ersatz-Seed.")
        agenten, raum_abm = lade_fuer_abm(RAUM_ANNAHMEN["replikat"], k=RAUM_ANNAHMEN["nachbarn_k"],
                                          seed="ersatz", **bev)
    raum = baue_raum(geo, wege, agenten, aktionen)
    n = len(agenten)
    # Mast je 100-m-Zelle: Die Zuordnung (Voronoi bzw. 1-km-Zelle) richtet sich nach dem
    # Mittelpunkt der 100-m-Zelle, also haben alle Menschen einer Zelle denselben Mast.
    # -1 = Zelle ohne Einwohner. Die Karte färbt damit das Versorgungsgebiet jedes Masts.
    zelle_mast = np.full(len(geo["zellen"]), -1)
    zelle_mast[raum["zelle"]] = raum_abm["mast"]
    print(f"{n} Menschen (synthetische Bevölkerung, Replikat {RAUM_ANNAHMEN['replikat']}), "
          f"{len(geo['einrichtungen'])} Einrichtungen, {raum_abm['mast_anzahl']} Masten "
          f"({RAUM_ANNAHMEN['mast_quelle']})")

    if "--masten-vergleich" in sys.argv:
        masten_vergleich(param, geo, wege, aktionen, intern)
        return

    # --- A) Monte Carlo je Szenario ---
    zeilen = []
    for key, s in SZENARIEN.items():
        for i in range(LAEUFE):
            erg = lauf(param, agenten, raum_abm, raum, s["sz"], seed=100 + i)
            zeilen.append({"szenario": key, "lauf": i, **kennzahlen(erg)})
        print(f"  Monte Carlo {s['titel']}: fertig ({time.time() - t0:.0f} s)")
    mc = pd.DataFrame(zeilen)
    zus = mc.drop(columns="lauf").groupby("szenario", sort=False).mean().round(3)
    zus = zus.rename(columns={"kippt": "p_kippt"})
    zus.to_csv(ERG / f"szenarien_monte_carlo{endung}.csv")
    print(zus.to_string())

    # --- B) Ein Beispiel-Lauf je Szenario für die Karte (gleicher Seed = fairer Vergleich) ---
    szen_out = {}
    for key, s in SZENARIEN.items():
        erg = lauf(param, agenten, raum_abm, raum, s["sz"], seed=7, aufzeichnen=True)
        v = erg["verlauf"]
        szen_out[key] = {
            "titel": s["titel"], "kontext": s["kontext"],
            "einstellungen": dict(s["sz"]),
            # Zählwerte: Folge von (Zelle, Code, Anzahl) als uint16, dazu die Zahl der Zeilen je Stunde
            "zaehl": packe(np.concatenate(erg["zaehl"]), np.uint16),
            "zaehl_laengen": [len(x) for x in erg["zaehl"]],
            "nachfrage_e": erg["nf_e"].tolist(),
            "last_e": np.round(erg["last_e"], 2).tolist(),
            "dunkel_ab_e": erg["dunkel_ab_e"].tolist(),
            "ausfall_fz": erg["ausfall_mast"].tolist(),
            "mast_an_h": erg["mast_h"],
            "verlauf": {c: [None if pd.isna(x) else round(float(x), 4) for x in v[c]] for c in v.columns},
            "mc": ohne_nan(zus.loc[key].to_dict()),
        }
        print(f"  Beispiel-Lauf {s['titel']}: Versorgungsgrad Ø {v.versorgungsgrad.mean():.2f}, "
              f"≥ 12 h ohne Essen/Wasser {v.je_luecke_lang.iloc[-1]:.0%}")

    sz0 = szenario_zusammenbauen({"einwohner_faktor": n / RAUM_ANNAHMEN["kapazitaet_bezug"]})
    out = {
        "n_agenten": n,
        "zellen_ew": raum["zellen_ew"].tolist(),     # Menschen je 100-m-Zelle (Reihenfolge wie geo.zellen)
        "mast_xy": np.round(np.asarray(raum_abm["mast_xy"], float), 1).tolist(),   # Mastpunkt (EPSG:3035)
        "mast_gewicht": np.asarray(raum_abm["mast_gewicht"]).tolist(),  # Standorte hinter dem Modellmast
        "mast_quelle": RAUM_ANNAHMEN["mast_quelle"],
        "zelle_mast": zelle_mast.tolist(),
        "kap_e": [round(float(k), 2) for k in kapazitaet_orte(sz0, raum, services)],
        "aktionen": aktionen, "services": services, "code_ort": CODE_ORT,
        "annahmen": RAUM_ANNAHMEN,
        "standard_szenario": {k: v for k, v in sz0.items() if isinstance(v, (int, float, str, list, dict, type(None)))},
        "oeffnung": {a: [oeffnungsfaktor(sz0, a, h) for h in range(1, sz0["stunden"] + 1)] for a in services},
        "laeufe_mc": LAEUFE,
        "distanz": "Straßennetz (OSM): Fußweg, mit Auto Fahrweg; zum Tanken immer Fahrweg",
        "szenarien": szen_out,
    }
    (AUS / f"simulation{endung}.json").write_text(json.dumps(out, ensure_ascii=False, default=float))
    print(f"Gespeichert: {AUS / f'simulation{endung}.json'} ({(AUS / f'simulation{endung}.json').stat().st_size / 1e6:.1f} MB), "
          f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
