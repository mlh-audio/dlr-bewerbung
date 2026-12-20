"""
Zusatzmerkmale für die synthetische Bevölkerung (Schritt 3f)
============================================================

Der Zensus liefert Alter, Haushalt und Wohnort.  Das ABM braucht mehr: Auto, Batterieradio,
Vorräte, Bargeld, Medikamente, Heizen ohne Strom, Risikowahrnehmung (PMT) usw.
Diese Merkmale weisen wir BEDINGT zu – also abhängig von Alter, Haushaltstyp und Wohnzelle –
auf drei Wegen:

1. Aus dem Zensus der Wohnzelle (echte Verteilung, Zufallsziehung je Haushalt):
   Heizungsart, Energieträger, Baujahrklasse des Gebäudes, Eigentum, Wohnfläche je Person.
   Daraus abgeleitet: heizung_ohne_strom und die Auskühl-Zeitkonstante tau_stunden.
2. Aus Quoten mit Quelle (merkmale_annahmen.json): Auto, Batterieradio (je Haushalt),
   Medikamente, eingeschränkte Mobilität, stromabhängiges Gerät (je Person, nach Alter).
   Bei Auto und Batterieradio wird eine Abstufung (z. B. nach Alter) so verschoben, dass der
   Gesamtanteil genau die belegte Quote trifft („Kalibrierung per Logit-Verschiebung“).
3. Hot-Deck aus den simulierten Befragten (daten/personen_skalen.csv): für alles, was nur der
   Fragebogen kennt (PMT-Skalen, Vertrauen, Kanäle, Vorräte …).  Jede erwachsene Person bekommt
   einen „Spender“ gleicher Altersklasse, gleichen Kinderstatus und gleichen Autostatus.
   Vorteil: Die Zusammenhänge zwischen den Fragebogenmerkmalen bleiben erhalten, und sie
   passen zu dem, woraus 02_auswertung.py die ABM-Parameter geschätzt hat.

Alle Werte sind SIMULIERT.  Quellen und Annahmen: merkmale_annahmen.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).resolve().parent
PROJEKT = ORDNER.parent
ANNAHMEN = json.loads((ORDNER / "merkmale_annahmen.json").read_text())

HEIZART = ["Fernheizung", "Etagenheizung", "Blockheizung", "Zentralheizung", "Einzel_Mehrraumoefen",
           "keine_Heizung"]
ENERGIE = ["Gas", "Heizoel", "Holz_Holzpellets", "Biomasse_Biogas", "Solar_Geothermie_Waermepumpen",
           "Strom", "Kohle", "Fernwaerme", "kein_Energietraeger"]
BAUJAHR = ["Vor1919", "a1919bis1948", "a1949bis1978", "a1979bis1990", "a1991bis2000", "a2001bis2010",
           "a2011bis2019", "a2020undspaeter"]
ALTERSKLASSEN = [0, 18, 30, 50, 65, 80, 200]       # Schichten für das Hot-Deck (unter 18 = Kind)

# Survey-Merkmale je PERSON (vom eigenen Spender) und je HAUSHALT (vom Spender der Vertretung)
SPENDER_PERSON = ["schwere_c", "selbstwirksamkeit_c", "bedrohung", "bewaeltigung", "furcht_c",
                  "vertrauen_behoerden_c", "vertrauen_hilfsorg_c", "vertrauen_medien_c",
                  "verantwortung_behoerden_c", "info_suche_c", "beachten_c", "kosten_c",
                  "kanal_app", "kanal_cb", "kanal_radio", "kanal_sirene", "kanal_nachbarn", "kanal_social",
                  "info_radio", "info_internet", "info_nachbarn", "info_anlaufstelle", "info_aushang",
                  "bus", "pflege", "erfahrung"]
SPENDER_HAUSHALT = ["vorrat_tage", "wasser_tage", "bargeld_euro", "vorsorge_licht", "vorsorge_kerzen",
                    "vorsorge_powerbank", "vorsorge_kocher", "vorsorge_decken", "vorsorge_hausapotheke",
                    "vorsorge_hygiene", "vorsorge_telefonliste", "vorsorge_wasserbehaelter", "bbk_index",
                    "bargeld"]                      # bargeld = Stufe 1–4 (VO02), passt zu bargeld_euro


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def auf_anteil_kalibrieren(p, ziel):
    """Verschiebt alle Wahrscheinlichkeiten auf der Logit-Skala um denselben Betrag, bis ihr
    Mittel genau `ziel` ist (Bisektion).  Abstufungen bleiben erhalten, das Niveau stimmt."""
    lo, hi = -10.0, 10.0
    for _ in range(60):
        mitte = (lo + hi) / 2
        if sigmoid(logit(p) + mitte).mean() < ziel:
            lo = mitte
        else:
            hi = mitte
    return sigmoid(logit(p) + (lo + hi) / 2)


def zelle_ziehen(rng, zaehler, zonen_zaehler, n):
    """Zieht n Kategorien aus der Zensus-Verteilung einer Zelle; ist dort alles geheim/0,
    aus der Verteilung der Zone."""
    v = np.nan_to_num(zaehler)
    if v.sum() <= 0:
        v = np.nan_to_num(zonen_zaehler)
    if v.sum() <= 0:
        v = np.ones(len(v))
    return rng.choice(len(v), size=n, p=v / v.sum())


def zuweisen(pers, z, rng):
    """Ergänzt die Personentabelle eines Replikats um alle Zusatzmerkmale."""
    a = ANNAHMEN
    n = len(pers)
    alter = pers["alter"].to_numpy()
    gu = pers["gu"].to_numpy() == 1
    erwachsen = alter >= 18
    pers["alter_10"] = alter / 10
    pers["ist_erwachsen"] = erwachsen.astype(int)
    # Haushaltsvertretung = Bezugsperson (rolle 1); sie "entscheidet" im ABM für Kinder mit
    pers["haushaltsvertretung"] = (pers["rolle"] == 1).astype(int)

    # ---------------- Haushaltstabelle (eine Zeile je Haushalt) ----------------
    hh = pers[pers.haushaltsvertretung == 1][["haushalt_id", "zellindex", "zone", "hh_typ", "hh_groesse",
                                              "alter", "gu"]].rename(columns={"alter": "alter_vertretung"})
    hh = hh.set_index("haushalt_id")
    kind_im_hh = pers.assign(k=alter < 18).groupby("haushalt_id").k.any()
    hh["kinder"] = kind_im_hh.reindex(hh.index).astype(int)
    H = len(hh)
    hgu = hh.gu.to_numpy() == 1

    # 1) Zensus der Wohnzelle: Heizung, Energieträger, Baujahr, Eigentum, Wohnfläche
    heiz = np.zeros(H, int)
    energie = np.zeros(H, int)
    bau = np.zeros(H, int)
    zonen_heiz = z.groupby("zone")[[f"heizart_{k}" for k in HEIZART]].sum()
    zonen_energie = z.groupby("zone")[[f"energie_{k}" for k in ENERGIE]].sum()
    zonen_bau = z.groupby("zone")[[f"baujahr_{k}" for k in BAUJAHR]].sum()
    zellen = hh.zellindex.to_numpy()
    for c in np.unique(zellen):
        sel = np.flatnonzero(zellen == c)
        zrow = z.loc[c]
        zo = zrow.zone
        heiz[sel] = zelle_ziehen(rng, zrow[[f"heizart_{k}" for k in HEIZART]].to_numpy(float),
                                 zonen_heiz.loc[zo].to_numpy(float), len(sel))
        bau[sel] = zelle_ziehen(rng, zrow[[f"baujahr_{k}" for k in BAUJAHR]].to_numpy(float),
                                zonen_bau.loc[zo].to_numpy(float), len(sel))
        e_zelle = zrow[[f"energie_{k}" for k in ENERGIE]].to_numpy(float)
        e_zone = zonen_energie.loc[zo].to_numpy(float)
        for j in sel:
            # Energieträger passend zur Heizungsart: Fernheizung -> Fernwärme; sonst aus der
            # Zellverteilung ohne Fernwärme; Einzelöfen nur Holz/Kohle/Strom/Öl/Gas
            if HEIZART[heiz[j]] == "Fernheizung":
                energie[j] = ENERGIE.index("Fernwaerme")
                continue
            erlaubt = np.ones(len(ENERGIE), bool)
            erlaubt[ENERGIE.index("Fernwaerme")] = False
            if HEIZART[heiz[j]] == "Einzel_Mehrraumoefen":
                erlaubt[:] = False
                for k in ("Holz_Holzpellets", "Kohle", "Strom", "Heizoel", "Gas"):
                    erlaubt[ENERGIE.index(k)] = True
            v = np.where(erlaubt, np.nan_to_num(e_zelle), 0)
            if v.sum() <= 0:
                v = np.where(erlaubt, np.nan_to_num(e_zone), 0)
            if v.sum() <= 0:
                v = erlaubt.astype(float)
            energie[j] = rng.choice(len(ENERGIE), p=v / v.sum())
    hh["heizungsart"] = np.array(HEIZART)[heiz]
    hh["energietraeger"] = np.array(ENERGIE)[energie]
    hh["baujahr_klasse"] = np.array(BAUJAHR)[bau]
    quote = z["eigentum_Eigentuemerquote"].to_numpy(float)
    zonen_quote = z.groupby("zone")["eigentum_Eigentuemerquote"].mean()
    q = quote[zellen]
    q = np.where(np.isnan(q), zonen_quote.reindex(hh.zone).to_numpy(), q)
    q = np.where(np.isnan(q), np.nanmean(quote), q)
    hh["eigentuemer"] = (rng.random(H) < q / 100).astype(int)
    hh["wohnflaeche_je_person"] = z["wfl_durchschnFlaechejeBew"].to_numpy(float)[zellen]

    # heizung_ohne_strom
    ofen_ohne_strom = (hh.heizungsart == "Einzel_Mehrraumoefen") & hh.energietraeger.isin(["Holz_Holzpellets", "Kohle"])
    hs = a["heizung_ohne_strom"]
    p_zusatz = np.where(hh.eigentuemer == 1, hs["zusatzofen_eigentuemer"], hs["zusatzofen_mieter"])
    hh["heizung_ohne_strom"] = (ofen_ohne_strom.to_numpy() | (rng.random(H) < p_zusatz)).astype(int)
    hh.loc[hgu, ["heizung_ohne_strom", "eigentuemer"]] = 0
    # Auskühlzeit tau nach Baujahr
    bereich = np.array([a["tau_stunden"]["bereich_nach_baujahr"][k] for k in hh.baujahr_klasse])
    hh["tau_stunden"] = rng.uniform(bereich[:, 0], bereich[:, 1]).round(1)
    # Stockwerk: Eigentum meist Ein-/Zweifamilienhaus (0–1), sonst Mehrfamilienhaus
    sw = a["stockwerk"]
    efh = (hh.eigentuemer.to_numpy() == 1) & (rng.random(H) < sw["eigentuemer_efh_anteil"])
    g = np.array(sw["mieter_gewichte_0_bis_8"])
    hh["stockwerk"] = np.where(efh, rng.integers(0, 2, H), rng.choice(9, size=H, p=g / g.sum()))

    # 2) Quoten: Auto (Haushalt)
    au = a["auto"]["grund_anteil_nach_typ"]
    av = hh.alter_vertretung.to_numpy()
    typ = hh.hh_typ.to_numpy()
    p_auto = np.select([(typ == 1) & (av < 65), (typ == 1) & (av < 80), typ == 1, np.isin(typ, [2, 3]), typ == 4],
                       [au["einpersonen_unter65"], au["einpersonen_65_79"], au["einpersonen_ab80"], au["paar"],
                        au["alleinerziehend"]], default=au["mehrpersonen_ohne_kernfamilie"])
    p_auto[~hgu] = auf_anteil_kalibrieren(p_auto[~hgu], a["auto"]["ziel_anteil_haushalte"])
    p_auto[hgu] = a["auto"]["gu"]
    hh["auto"] = (rng.random(H) < p_auto).astype(int)
    # Batterieradio (Haushalt): Altersgradient, kalibriert auf 49,6 %
    br = a["kanal_batterieradio"]
    p_radio = sigmoid(logit(br["ziel_anteil_haushalte"]) + br["alterssteigung_logit_je_jahr"] * (av - 50))
    p_radio = auf_anteil_kalibrieren(p_radio, br["ziel_anteil_haushalte"])
    hh["kanal_batterieradio"] = (rng.random(H) < p_radio).astype(int)
    # Autoradio (Haushalt): wie 01_survey_simulieren.py (WK01_08): mit Auto 90 %, ohne Auto 0.
    # Je Haushalt statt je Person, weil das Radio zum Auto gehört.
    ar = a["kanal_autoradio"]
    hh["kanal_autoradio"] = np.where(hh.auto == 1, rng.random(H) < ar["anteil_mit_auto"], 0).astype(int)

    # 3) Hot-Deck: Spender aus den simulierten Befragten
    spender = pd.read_csv(PROJEKT / "daten" / "personen_skalen.csv")
    s_klasse = np.digitize(spender.alter, ALTERSKLASSEN) - 1
    schicht_s = pd.Series(list(zip(s_klasse, spender.kinder, spender.auto)))
    gruppen = {k: np.array(v) for k, v in schicht_s.groupby(schicht_s).groups.items()}
    nur_alter = {k: np.flatnonzero(s_klasse == k) for k in np.unique(s_klasse)}

    def spender_ziehen(klasse, kinder, auto):
        out = np.empty(len(klasse), int)
        for i, (k, ki, au_) in enumerate(zip(klasse, kinder, auto)):
            kand = gruppen.get((k, ki, au_))
            if kand is None or len(kand) == 0:
                kand = nur_alter.get(k, nur_alter[max(nur_alter)])
            out[i] = rng.choice(kand)
        return out

    # Personen bekommen Haushaltswerte (kinder, auto) für die Schichtung
    pers = pers.merge(hh[["kinder", "auto", "kanal_batterieradio", "kanal_autoradio", "heizungsart", "energietraeger",
                          "baujahr_klasse", "eigentuemer", "wohnflaeche_je_person", "heizung_ohne_strom",
                          "tau_stunden", "stockwerk"]], left_on="haushalt_id", right_index=True, how="left")
    klasse = np.clip(np.digitize(np.maximum(alter, 18), ALTERSKLASSEN) - 1, 1, 5)
    sp = spender_ziehen(klasse, pers.kinder.to_numpy(), pers.auto.to_numpy())
    # Kinder: Spender der Haushaltsvertretung
    vertreter_spender = pd.Series(sp[pers.haushaltsvertretung.to_numpy() == 1],
                                  index=pers.haushalt_id[pers.haushaltsvertretung == 1])
    sp_hh = vertreter_spender.loc[pers.haushalt_id].to_numpy()
    sp = np.where(erwachsen, sp, sp_hh)
    pers["spender_person"] = spender.person.to_numpy()[sp]
    pers["spender_haushalt"] = spender.person.to_numpy()[sp_hh]
    for k in SPENDER_PERSON:
        pers[k] = spender[k].to_numpy()[sp]
    for k in SPENDER_HAUSHALT:
        pers[k] = spender[k].to_numpy()[sp_hh]

    # 2b) Quoten je Person nach Alter (Medikamente, Mobilität, Gerät)
    m = a["medikamente"]
    p_med = np.where(erwachsen, np.minimum(0.6, 0.15 + 0.009 * (alter - 18)), m["kinder"])
    p_mob = np.where(erwachsen, np.minimum(0.4, 0.02 + 0.006 * np.maximum(alter - 50, 0)),
                     a["mobil_eingeschraenkt"]["kinder"])
    p_ger = np.where(erwachsen, np.minimum(0.05, 0.005 + 0.0005 * (alter - 18)), a["strom_geraet"]["kinder"])
    alt_gu = gu & (alter >= 65)
    p_med = np.where(alt_gu, m["gu_ab65"], p_med)
    p_mob = np.where(alt_gu, a["mobil_eingeschraenkt"]["gu_ab65"], p_mob)
    pers["medikamente"] = (rng.random(n) < p_med).astype(int)
    pers["mobil_eingeschraenkt"] = (rng.random(n) < p_mob).astype(int)
    pers["strom_geraet"] = (rng.random(n) < p_ger).astype(int)
    # Dauermedikation kühlpflichtig (z. B. Insulin): wie 01_survey_simulieren.py, 15 % der
    # Personen mit Medikamenten (vorher kam der Wert vom Spender und passte nicht zu medikamente)
    pers["medikamente_kuehl"] = (pers.medikamente.to_numpy() *
                                 (rng.random(n) < a["medikamente_kuehl"]["anteil_bei_medikamenten"])).astype(int)
    # Medikamentenvorrat in TAGESKLASSEN wie Fragebogen VO04 und 01_survey_simulieren.py
    # (Nachtrag 10c): latente Tage ~ Gamma(2; 4), auf 0–60 begrenzt, dann Klassenmitte
    # unter 3 Tage -> 1,5 | 3–6 Tage -> 4,5 | 7 Tage und mehr -> 10.  Ohne Dauermedikation 0.
    mv = a["medikamente_vorrat"]
    tage = np.clip(rng.gamma(mv["gamma_form"], mv["gamma_skala"], n), 0, mv["max_tage"])
    klasse = np.select([tage < mv["grenzen_tage"][0], tage < mv["grenzen_tage"][1]],
                       mv["klassenmitten"][:2], mv["klassenmitten"][2])
    pers["medikamente_vorrat"] = np.where(pers.medikamente == 1, klasse, 0.0)
    # GU: Einrichtung versorgt (Vorrat), kein eigenes Auto, kein Bargeldbedarf modelliert
    pers.loc[gu, "vorrat_tage"] = a["gu_vorrat_tage"]["wert"]
    pers.loc[gu, "wasser_tage"] = a["gu_vorrat_tage"]["wert"]
    # Haushaltsgröße und Wasser in Litern wie im Fragebogen (VO01: Liter = Tage · 2 l · Personen),
    # jetzt mit der ECHTEN Haushaltsgröße der Synthese statt der des Spenders
    pers["haushalt"] = pers["hh_groesse"].to_numpy()
    pers["wasser_liter"] = (pers["wasser_tage"] * 2 * pers["haushalt"]).round(0)
    return pers
