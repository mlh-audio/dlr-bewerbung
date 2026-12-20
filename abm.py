"""
SCHRITT 3 – Das agentenbasierte Modell
======================================

Jeder Agent ist ein simulierter Mensch. Er bekommt
  - Eigenschaften   -> gezogen aus den Befragten (synthetische Bevölkerung), darunter
                       PMT-Bewertung (Bedrohung, Bewältigung), Warnkanäle, Vertrauen,
                       Förderer und Hindernisse
  - eine Entscheidungsregel -> das Hazardmodell (Rate pro Stunde) aus Schritt 2
  - Nachbarn        -> er sitzt auf einem Gitter und sieht die 8 Zellen um sich herum
  - einen Vorrat    -> wie viele Stunden er noch ohne Einkauf auskommt (sinkt jede Stunde)

Die Umgebung hat vier "KRITIS-Services" mit begrenzter Kapazität pro Stunde:
Supermarkt, Tankstelle, Apotheke/Arzt und Anlaufstelle (Notfall-Infopunkt, Wärmestube,
Notruf). Als fünfte Möglichkeit kann ein Agent das Gebiet verlassen (zu Verwandten
außerhalb): Dafür gibt es keine Schlange, aber wer mit dem Auto fährt, tankt oft vorher,
und jede Abreise ist Verkehrsaufkommen. Danach fällt der Agent aus der lokalen Nachfrage.

Zeitschleife (1 Schritt = 1 Stunde). Seit 17.12.2026 durchläuft jeder Agent die Kette
des Protective Action Decision Model (PADM, Lindell & Perry 2012); die Bewertung in der
Mitte ist die Protection Motivation Theory (PMT, Rogers 1975/1983). Quellen vor
Veröffentlichung prüfen.
  0. Verbrauchen:  Jeder Vorrat sinkt um 1 Stunde (bei Kältewelle schneller).
  1. Hinweisreize: Dauer des Ausfalls; Umweltreiz wie in der Vignette (Supermarkt oder
                   Tankstelle wegen des Ausfalls zu/stark eingeschränkt oder ausverkauft);
                   Anteil der Nachbarn, die seit Beginn schon los sind (gekappt bei 75 %);
                   Warnungen.
  2. Empfang:      Eine Warnung kommt nur über Kanäle an, die der Agent hat und die gerade
                   funktionieren. Ohne Mobilfunk erreichen App, Cell Broadcast und soziale
                   Medien niemanden mehr; Batterieradio, Autoradio, Sirene und Nachbarn schon.
  3. Beachten und Verstehen: PERSONENEIGENSCHAFTEN, einmal je Agent gewürfelt (abhängig vom
                   Vertrauen in Behörden, geschätzt in Schritt 2). Die Wirkung einer
                   empfangenen Warnung auf die Rate hängt geschätzt von beachten_c ab
                   (warnung × beachten). Verstehen lenkt zu Notdienst/Anlaufstelle.
                   Eine Sirene allein sagt nicht, was zu tun ist.
  4. Bewertung (PMT): Bedrohung, Bewältigung und Furcht aus der Befragung; Kälte erhöht
                   die Bedrohung, eine Kampagne die Bewältigung.
  5. Reaktion:     Gesamtreaktion als ZUSTAND (adaptiv, informieren, abwarten, horten,
                   verdrängen; multinomiales Logit aus Schritt 2). Neubewertung nur, wenn
                   sich die Lage ändert (Beginn, erste Warnung, Umweltreiz, Kälte, Ende der
                   Infosuche); dabei zählen Warnung, Umweltreiz und Nachbarn als Hinweisreize.
                   Die Reaktion wirkt mit GESCHÄTZTEN Koeffizienten auf die Rate (abwarten
                   und verdrängen senken sie, horten erhöht sie). Informieren kostet Zeit
                   (ggf. an der Anlaufstelle); ein Hortkauf nimmt mehr mit (Annahme).
  6. Entscheiden:  Rate pro Stunde aus dem Hazardmodell: p = 1 − exp(−exp(eta)), mit dem
                   Vorrat ZU BEGINN wie in der Befragung. Ist der aktuelle Vorrat
                   aufgebraucht, muss man los (Notfall-Wahrscheinlichkeit).
  7. Förderer und Hindernisse: ohne Auto und Bus oder mit Pflegeverantwortung kein
                   Wegfahren; eingeschränkt Mobile suchen Informationen nicht an der
                   Anlaufstelle; ein medizinisches Gerät macht nach Akku-Ende dringend.
  8. Ziel:         multinomiales Logit wählt, wohin (tanken nur mit Auto; Vertrauen in
                   Hilfsorganisationen und Handlungskosten gehen ein).
  9. Versorgung:   Jede Einrichtung bedient höchstens ihre Kapazität. Wer bedient wird,
                   füllt seinen Vorrat auf. Der Rest bleibt in der Schlange, sichtbar für
                   die Nachbarn; wer zu lange wartet, gibt auf und geht unversorgt heim.

Seit 17.12.2026 (Nachtrag 6) außerdem, jeweils mit Aus-Schalter in STANDARD_SZENARIO:
  - Tagesrhythmus: Stunde 1 = 7 Uhr; nachts (22–7 Uhr) ist die Rate loszugehen × nacht_faktor.
  - Öffnungszeiten: Wer ein geschlossenes Ziel wählt, wartet auf die Öffnung. Außerhalb der
    Öffnungszeit bleibt nur der Notdienst (geschlossen_rest, z. B. Apotheke 20 %), und den
    nutzt nur, wer medizinisch dringend ist. Wer bei Ladenschluss noch ansteht, geht heim.
  - Ruhezeit nach der Versorgung wächst mit dem Vorrat (ruhezeit()).
  - Lagerbestände: Jede Bedienung verbraucht Lager; leeres Lager = ausverkauft.
  - Nutzen der Warnung: Wer sie verstanden hat, wird zu Notdienst/Anlaufstelle gelenkt und
    meidet überlastete Services; die Stadt stockt die Anlaufstelle nach der Warnung auf.

Seit Review 2 (17.12.2026, Nachtrag 7): Schritte 1, 3, 5, 6 und 8 wie oben beschrieben;
Details in ergebnisse/AENDERUNGEN_C.md.

Was ist neu gegenüber der ersten Version (Arbeitspaket C)?
  - Vorräte als Zustand, Agenten können mehrfach losgehen
  - Sichtbarkeit für Nachbarn ist zeitlich begrenzt ("in den letzten 24 h unterwegs")
  - Geduld: nach einigen Stunden in der Schlange gibt man auf
  - Compound Event 1: Ausfall des Mobilfunknetzes (Warnungen erreichen nur noch Radiohörer)
  - Compound Event 2: Kältewelle als zweite Krise (Frost: kalte Wohnungen ohne Heizung,
    mehr Bedarf an Wärmestube und Arzt, schnellerer Verbrauch). Bis 17.12.2026 war das
    eine Hitzewelle; ersetzt, damit Modell und Serious Game ein Winterszenario sind.
  - Kritikalitätsindex pro Service: Nachfrage / Kapazität in jeder Stunde
  - (17.12.2026) "wohnung_verlassen" aufgeteilt in "anlaufstelle" (mit Kapazität) und
    "gebiet_verlassen" (ohne Kapazität, Abreise); neue Merkmale medikamente und
    heizung_ohne_strom gehen über das multinomiale Logit in die Zielwahl ein

WICHTIG: Alle Zahlen unter "Annahmen" sind gesetzt, NICHT aus Daten geschätzt.
Geschätzt (aus daten/parameter.json) sind die Entscheidungs-, Ziel- und Reaktionsgewichte
und die PADM-Wahrscheinlichkeiten (Beachten, Verstehen).
Alle Daten des Projekts sind simuliert.
"""
import json
import os
import time
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ORDNER = Path(__file__).parent

# Zustandscodes für das Gitter (für Animationen, z. B. die Web-Demo)
ZUHAUSE, SCHLANGE, UNTERWEGS, VERSORGT, OHNE_VORRAT, ABGEREIST = 0, 1, 2, 3, 4, 5
ZUSTAND_NAMEN = {ZUHAUSE: "zuhause (noch nie los)", SCHLANGE: "in der Schlange",
                 UNTERWEGS: "unterwegs (gerade bedient)", VERSORGT: "versorgt (wieder zuhause)",
                 OHNE_VORRAT: "zuhause, Vorrat aufgebraucht", ABGEREIST: "hat das Gebiet verlassen"}

# Das Ziel ohne Warteschlange: Wer es wählt, verlässt die Region (ggf. nach dem Tanken)
ABREISE = "gebiet_verlassen"

SZENARIO_DATEI = ORDNER / "daten" / "szenario.json"


def _regler_laden(d, sz):
    """Regler-Standardwerte aus szenario.json (Block "regler", Feld "wert")."""
    for k, e in d.get("regler", {}).items():
        if k in sz and isinstance(e, dict) and "wert" in e:
            sz[k] = e["wert"]


def szenario_datei_laden(sz, pfad=SZENARIO_DATEI):
    """Überträgt die gemeinsamen Szenariowerte (daten/szenario.json) in ein Szenario-Dict.
    So nutzen ABM, Spiel und Survey dieselben Temperaturen. Fehlt die Datei, bleiben die
    Rückfallwerte aus STANDARD_SZENARIO stehen."""
    if not pfad.exists():
        return sz
    d = json.loads(pfad.read_text(encoding="utf-8"))
    t, k = d.get("temperatur", {}), d.get("kaeltewelle", {})
    zuordnung = {"temperatur_aussen": t.get("aussen_tag"), "temperatur_aussen_nacht": t.get("aussen_nacht"),
                 "tag_von_uhr": t.get("tag_von_uhr"), "tag_bis_uhr": t.get("tag_bis_uhr"),
                 "temperatur_start": t.get("innen_start"), "tau_min": t.get("tau_stunden_min"),
                 "tau_max": t.get("tau_stunden_max"), "heizung_ohne_strom_temperatur": t.get("innen_mit_ofen"),
                 "warm_schwelle": t.get("warm_schwelle"), "kalt_schwelle": t.get("kalt_schwelle"),
                 "kaelte_temperatur_aussen": k.get("aussen_tag"),
                 "kaelte_temperatur_aussen_nacht": k.get("aussen_nacht")}
    for schluessel, wert in zuordnung.items():
        if wert is not None:
            sz[schluessel] = wert
    # Seit Nachtrag 9: Uhrzeit, Öffnungszeiten, Netz, Notstrom, Wasser, Bargeld, Sirene, BBK
    if "start_uhr" in d:
        sz["startzeit_uhr"] = d["start_uhr"]
    for a, z in d.get("oeffnungszeiten", {}).items():
        sz.setdefault("oeffnungszeiten", {})[a] = z
    for a, w in d.get("geschlossen_rest", {}).items():
        sz.setdefault("geschlossen_rest", {})[a] = w
    netz = d.get("netz", {})
    # Seit Nachtrag 11: zwei Mobilfunk-Kurven (großflächig / Berlin mit Aggregaten), eine ist Standard
    if netz.get("standard_variante") in netz.get("varianten", {}):
        netz = {**netz, "verfuegbarkeit": netz["varianten"][netz["standard_variante"]]["verfuegbarkeit"]}
    for quelle, ziel in [("verfuegbarkeit", "netz_kurve"), ("mast_block_zellen", "mast_block"),
                         ("akku_start_min", "akku_start_min"), ("akku_start_max", "akku_start_max"),
                         ("akku_verbrauch_pro_h", "akku_verbrauch"),
                         ("akku_verbrauch_ohne_netz_pro_h", "akku_verbrauch_ohne_netz")]:
        if quelle in netz:
            sz[ziel] = netz[quelle]
    ns = d.get("notstrom", {})
    if "anteil" in ns:
        sz["notstrom_anteil"] = {**sz.get("notstrom_anteil", {}), **ns["anteil"]}
    if "rest_ohne_strom" in ns:
        sz["rest_ohne_strom"] = {**sz.get("rest_ohne_strom", {}), **ns["rest_ohne_strom"]}
    if "diesel_stunden" in ns:
        sz["notstrom_stunden"] = ns["diesel_stunden"]
    if "diesel_nachschub" in ns:
        sz["diesel_nachschub"] = list(ns["diesel_nachschub"])
    w = d.get("wasser", {})
    if "verfuegbarkeit" in w:
        sz["wasser_kurve"] = w["verfuegbarkeit"]
    if "anlaufstelle_bonus" in w:
        sz["wasser_anlaufstelle_bonus"] = w["anlaufstelle_bonus"]
    g = d.get("bargeld", {})
    for quelle, ziel in [("einkauf_euro", "einkauf_euro"), ("karte_braucht_netz", "karte_braucht_netz"),
                         ("anteil_falls_unbekannt", "bargeld_anteil"), ("ohne_bargeld_erfolg", "ohne_bargeld_erfolg")]:
        if quelle in g:
            sz[ziel] = g[quelle]
    if "reichweite" in d.get("sirene", {}):
        sz["sirene_reichweite"] = d["sirene"]["reichweite"]
    if "vorrat_tage_empfohlen" in d.get("bbk", {}):
        sz["bbk_vorrat_tage"] = d["bbk"]["vorrat_tage_empfohlen"]
    if d.get("grundannahmen", {}).get("warnung_ab") is not None:
        sz["warnung_ab"] = d["grundannahmen"]["warnung_ab"]
    # Seit Nachtrag 10: Dauer, Stockwerk-Regel, Lautsprecher und alle übrigen ABM-Annahmen
    # (Block "abm_annahmen": je Schlüssel "wert", "typ", "begruendung", "quelle"). So steht
    # JEDE gesetzte Zahl mit ihrer Begründung an einer Stelle; abm.py hat nur Rückfallwerte.
    if d.get("grundannahmen", {}).get("dauer_stunden") is not None:
        sz["stunden"] = d["grundannahmen"]["dauer_stunden"]
    if "stockwerk_zuerst_ab" in w:
        sz["wasser_stockwerk_ab"] = w["stockwerk_zuerst_ab"]
    ls = d.get("lautsprecher", {})
    for quelle, ziel in [("empfang_pro_stunde", "lautsprecher_empfang"),
                         ("ab_stunden_nach_warnung", "lautsprecher_vorlauf"), ("nur_tags", "lautsprecher_nur_tags")]:
        if quelle in ls:
            sz[ziel] = ls[quelle]
    for schluessel, eintrag in d.get("abm_annahmen", {}).items():
        if schluessel not in sz:
            continue                     # reine Dokumentation (z. B. bewusst nicht modelliert)
        wert = eintrag["wert"] if isinstance(eintrag, dict) and "wert" in eintrag else eintrag
        if isinstance(wert, dict) and isinstance(sz.get(schluessel), dict):
            sz[schluessel] = {**sz[schluessel], **wert}
        else:
            sz[schluessel] = wert
    _regler_laden(d, sz)
    return sz


def szenarien_laden(pfad=SZENARIO_DATEI):
    """Die gemeinsamen Szenarien aus daten/szenario.json (R0, B1–B4, C1–C3, D1–D4 und D*_C3, X1):
    {id: {"name": …, "gruppe": …, "kontext": …, "abm": {Overrides für simuliere()}}} in Dateireihenfolge."""
    d = json.loads(pfad.read_text(encoding="utf-8"))
    return {e["id"]: {"name": e["name"], "gruppe": e.get("gruppe", ""), "kontext": e["kontext"],
                      "abm": dict(e["abm"])}
            for e in d.get("szenarien", [])}


def faktoren_laden(pfad=SZENARIO_DATEI):
    """Faktoren von Design A (Paket V2) aus szenario.json: ({Faktor: [Overrides je Stufe]}, Basis).
    Basis = {"abm": Overrides für alle Zellen, "bevoelkerung": Schalter der Bevölkerung}."""
    d = json.loads(pfad.read_text(encoding="utf-8"))
    faktoren = {k: [dict(st["abm"]) for st in v["stufen"]]
                for k, v in d.get("faktoren_v2", {}).items() if not k.startswith("_")}
    return faktoren, d.get("v2_basis", {"abm": {}, "bevoelkerung": {}})


def zelle_szenario(stufen, faktoren=None, basis=None):
    """Overrides einer Zelle von Design A, z. B. zelle_szenario({"K": 1, "S": 1}).
    Fehlende Faktoren stehen auf Stufe 0. Verschachtelte dicts (kapazitaet) werden zusammengeführt."""
    if faktoren is None:
        faktoren, basis = faktoren_laden()
    sz = dict((basis or {}).get("abm", {}))
    for f, stufe_f in stufen.items():
        for k, v in faktoren[f][stufe_f].items():
            sz[k] = {**sz.get(k, {}), **v} if isinstance(v, dict) and isinstance(sz.get(k), dict) else v
    return sz


def stufe(kurve, h):
    """Wert einer Stufenfunktion [[ab_stunde, wert], …] in Stunde h (letzte Stufe mit ab ≤ h)."""
    wert = kurve[0][1]
    for ab, w in kurve:
        if h >= ab:
            wert = w
    return wert


STANDARD_SZENARIO = {
    # --- Grundszenario (wie bisher) ---
    "n_seite": 50,              # 50 x 50 = 2.500 Agenten
    "stunden": 72,              # Dauer des Stromausfalls
    "warnung_ab": 3,            # ab Stunde 3 offizielle Warnung (Berlin 2026: 2 h 45 min; None = keine)
    "sozial_faktor": 1.0,       # Multiplikator auf den geschätzten Nachbar-Effekt
    "absicht_korrektur": True,  # Spiel-Niveau (Format-Effekt Spiel vs. Survey, NICHT echtes Verhalten; S5)
    "kapazitaet": {             # Personen pro Stunde (für 2.500 Einwohner) – ANNAHME
        # Seit Paket C höher als vorher (45/25/15/40), weil Agenten jetzt mehrfach losgehen.
        # Gewählt so, dass das Standard-Szenario knapp UNTER dem Kipppunkt liegt.
        # Apotheke/Arzt 25 -> 35 (17.12.2026): Mit dem Merkmal "medikamente" wählen mehr
        # Agenten dieses Ziel; 35 stellt den Abstand zum Kipppunkt wie vorher her.
        # Anlaufstelle (17.12.2026): gesetzte Annahme – ein Notfall-Infopunkt/Wärmestube,
        # der pro Stunde 10 Anliegen bearbeitet. "gebiet_verlassen" hat KEINE Kapazität.
        # Seit dem Tagesrhythmus (17.12.2026) gilt die Kapazität PRO ÖFFNUNGSSTUNDE: × 1,6
        # (60/40/35 -> 96/64/56), so dass die Tagesleistung ähnlich bleibt (60 × 24 h ≈ 96 × 14 h)
        # und das Standard-Szenario wieder knapp unter dem Kipppunkt liegt. Anlaufstelle rund
        # um die Uhr, daher unverändert 10 (nach der Warnung ×2, siehe warnung_kapazitaet).
        # Seit Review 2 (Nachtrag 7): Anlaufstelle 10 -> 12. Die Gesamtreaktion ist jetzt ein
        # Zustand mit Neubewertung bei neuen Hinweisreizen, und Vertrauen in Hilfsorganisationen
        # lenkt zur Anlaufstelle; 12 stellt den Abstand zum Kipppunkt wie vorher her.
        # Seit Nachtrag 9: Anlaufstelle 12 -> 50. Der KAT-Leuchtturm bündelt jetzt Notruf,
        # Information, Trinkwasser, Handy laden und Wärmestube; mit realistischem Notstrom
        # sind Läden, Tankstellen und Apotheken knapp, viele weichen hierher aus. 50 ist so
        # gewählt, dass das Grundszenario S1 knapp UNTER dem Kipppunkt liegt (Kalibrierung,
        # keine Messung; nach der Warnung ×2, siehe warnung_kapazitaet).
        # Seit Nachtrag 10 (Annahmen-Register): KEINE Kalibrierung mehr. Die Anlaufstelle wird
        # von unten hergeleitet (daten/szenario.json, abm_annahmen.kapazitaet): 4 Kräfte × 12
        # kurze Anliegen pro Stunde = 48 je KAT-Leuchtturm; die 2.500 Agenten sind 27 % der
        # rund 9.300 Einwohner je Leuchtturm in Sankt Augustin -> 13. Ob das reicht, ist jetzt
        # ein ERGEBNIS: 05 rechnet aus, welche Kapazität je Szenario nötig wäre.
        # Die Werte hier sind nur Rückfall, wenn szenario.json fehlt.
        "einkaufen": 96, "tanken": 64, "apotheke_arzt": 56, "anlaufstelle": 13,
    },
    # --- Nachtrag 10 (Begründungen in daten/szenario.json) ---
    "anlaufstelle_ab": 2,       # KAT-Leuchttürme erst ab Stunde 2 besetzt (Alarmierung der Feuerwehr)
    "dunkel_faktor": 0.6,       # Dämmerung/Dunkelheit außerhalb tag_von..tag_bis (aber nicht Nacht): Rate × 0,6
    "wasser_stockwerk_ab": 6,   # ab diesem Stockwerk verliert man das Leitungswasser zuerst
    "lautsprecher_empfang": 0.05,   # Lautsprecherwagen/Aushang: p je Stunde (tags), alle Anwesenden
    "lautsprecher_vorlauf": 2,      # ... ab so vielen Stunden nach der ersten Warnung
    "lautsprecher_nur_tags": True,
    "versorgung_luecke_stunden": 12,
    # Akute Ereignisse (Nachtrag 10, Frage Marvin): jemand wird krank oder verletzt sich
    "akut_rate_pro_tag": 0.01,      # je Person und Tag (Kälte, Kerzen, Stürze, Infekte)
    "akut_kinder_faktor": 2.0,      # Haushalte mit Kindern: doppelt so oft
    "akut_hausapotheke_loest": 0.5, # mit Hausapotheke lässt sich die Hälfte zu Hause lösen
    "akut_arzt_bonus": 2.0,         # offener Akutfall: Zusatznutzen Apotheke/Arzt und Anlaufstelle (Notruf)
    "medikamente_nachkauf_tage": 7, # Apotheke gibt bei Dauermedikation eine Wochenpackung aus
    "anlaufstelle_unbekannt_malus": 1.5,   # wer weder gewarnt ist noch die Leuchttürme kennt
    # --- Kettenprüfung (report/ketten_pruefung.md), Begründungen in daten/szenario.json ---
    "akut_schwer_anteil": 0.3,      # B4: Anteil der Akutfälle, die Rettungsdienst/Klinik brauchen
    "rettungsdienst_pro_stunde": 0.5,   # B4: Einsätze je Stunde für 2.500 Ew. (im Ausfall verstärkt)
    "waerme_plaetze": 11,           # B5: Plätze in der Wärmestube je 2.500 Ew. (40 je Leuchtturm)
    "waerme_dauer_min": 4, "waerme_dauer_max": 8,   # B5: Aufenthalt in Stunden
    "autoradio_rate": 0.05,         # B6: p je Stunde, dass jemand zu Hause bewusst ins Auto geht und Radio hört
    "auto_laden_pro_fahrt": 0.3,    # B6: Handy lädt nur bei Fahrten (+30 % Akku)
    "leuchtturm_laden": 0.5,        # B21: eine Stunde am Leuchtturm lädt den Akku um 50 %
    "einkauf_kosten_euro": 40,      # B9: jeder Einkauf/Tankvorgang/rezeptfreie Kauf kostet so viel
    "bus_shuttle_ab": None,         # B17: Busse fahren nur als angekündigter Shuttle (None = gar nicht)
    # --- Statistikprüfung (report/statistik_pruefung.md) ---
    "einwohner_faktor": 1.0,        # skaliert alle "je 2.500 Ew."-Werte (Karte, volle Stadt)
    "anlaufstelle_verschiebung": 0.0,   # Kalibrierung Zielwahl Anlaufstelle an Berlin 2025 (szenario.json)
    "folgegang_modus": "bedarf",    # S4: Folgegänge nach Bedarf ("hazard" = alte Erstereignis-Rate)
    "folge_schwelle_tage": 1.0,     # S4: unter 1 Tag Vorrat/Wasser wird nachgekauft
    "folge_rate": 0.2,              # S4: ... mit 20 % je Stunde (tags; nachts gedämpft)   # Versorgungsmaß: ≥ so viele Stunden am Stück ohne Essen/Wasser
    "abreise_tanken_anteil": 0.5,  # Anteil der Abreisenden MIT Auto, die vorher tanken (Annahme)
    # --- Annahmen zu Vorräten und Mehrfach-Ausgängen (gesetzt, nicht geschätzt) ---
    "nachkauf_tage": 3.0,       # wer bedient wurde, hat danach so viele Tage mehr Vorrat
    "not_wahrscheinlichkeit": 0.5,  # p pro Stunde, loszugehen, wenn der Vorrat bei 0 ist
    "sichtbar_stunden": 24,     # nur für nachbarn_modus = "sichtbar": so lange "sehen" Nachbarn,
                                # dass jemand unterwegs war
    # Sozialer Hinweisreiz wie in der Vignette (seit Review 2): kumulativer Anteil der
    # 8 Nachbarn, die seit Beginn schon losgegangen (oder abgereist) sind, gekappt bei 0,75
    # (höchste Stufe der Vignette; darüber wäre es eine Extrapolation).
    "nachbarn_modus": "kumulativ",  # "kumulativ" (Standard) oder "sichtbar" (alt: letzte 24 h)
    "nachbarn_max": 0.75,
    "geduld_stunden": 6,        # nach so vielen Stunden in der Schlange gibt man auf
    "ruhe_nach_versorgung": 24,  # feste Ruhezeit nach erfolgreichem Gang (nur, wenn
                                # ruhe_anteil_vorrat = None; sonst variable Ruhezeit, siehe unten)
    "ruhe_nach_aufgeben": 2,    # so lange wartet man nach dem Aufgeben bis zum nächsten Versuch
    # --- Compound Event 1: Mobilfunkausfall ---
    "netzausfall_ab": None,     # Stunde, ab der das Handynetz KOMPLETT ausfällt (None = nie).
                                # Seit Nachtrag 9 nur noch Schalter für "gar kein Netz"; der
                                # realistische gestufte Ausfall steckt in netz_kurve.
    # --- Seit Nachtrag 9 (17.12.2026, Review 3): gestufter Mobilfunkausfall schon im Grundszenario.
    # netz_kurve: Stufen [ab_stunde, Anteil funktionierender Masten]. Rückfallwert = Netz
    # läuft immer; daten/szenario.json setzt den realistischen Verlauf.
    "netz_kurve": [[0, 1.0]],
    "mast_block": 10,           # ein Mast versorgt 10 × 10 Gitterzellen
    "akku_start_min": 0.3, "akku_start_max": 1.0,   # Handy-Akku zu Beginn (Anteil)
    "akku_verbrauch": 0.02,     # pro Stunde mit Netz
    "akku_verbrauch_ohne_netz": 0.03,   # pro Stunde ohne Netz (Netzsuche kostet Strom)
    # Leitungswasser: Stufen [ab_stunde, Anteil der Haushalte mit Wasser]
    "wasser_kurve": [[0, 1.0]],
    "wasser_anlaufstelle_bonus": 0.5,   # ohne Wasser: Zusatznutzen Anlaufstelle (Trinkwasserausgabe)
    # Bezahlen: Geldautomaten gehen nicht; Karte nur, wo der Mast am Standort läuft
    "einkauf_euro": 40,         # wer mindestens so viel Bargeld hat, kann bar zahlen
    "karte_braucht_netz": True,
    "bargeld_anteil": 0.5,      # nur falls personen_skalen.csv kein bargeld_euro hat
    "ohne_bargeld_erfolg": 0.3,  # ohne Geld gelingt ein Kauf nur so oft (anschreiben, leihen)
    "ohne_geld_malus": 1.5,     # wer einmal ohne Geld abgewiesen wurde, meidet Läden danach (Annahme)
    "sirene_reichweite": 1.0,   # Anteil der Bevölkerung im Hörbereich einer Sirene
    # BBK-Vorsorge (Szenario S7): alle Haushalte nach dem BBK-Ratgeber ausgestattet
    "bbk_vorsorge": False,
    "bbk_vorrat_tage": 10,
    # Regler (Nachtrag 11, Marvins Frage): Anteil der Haushalte, die nach BBK vorgesorgt haben
    # (0–1). None = Status quo aus den Daten (bzw. 1, wenn bbk_vorsorge = True). Haushalte, die
    # schon vorgesorgt haben, bleiben es; weitere werden zufällig je Haushalt ergänzt.
    # Standard 0,10 = Status quo (Annahme, Spanne 5–20 %): NeuENV 2013 16,6 % nur Lebensmittel für
    # ca. 2 Wochen (BT-Drs. 20/3009), YouGov/dpa 01/2026 51 % ≥ 3 Tage Vorrat; vollständige
    # BBK-Vorsorge (Essen + Wasser + Radio) liegt sicher darunter (kontext/empirie_stromausfaelle.md, 5).
    "bbk_anteil": 0.10,
    # Regler (Nachtrag 11): Anteil mit Batterie-/Kurbelradio (0–1). None = wie in den Daten.
    # Standard 0,25 (Deutschland ca. 22 %, nicht repräsentativ); Sensitivität 0,50 (Spanien 2025).
    # Gilt auch für die synthetische Bevölkerung, deren Radio-Spalte vom Spender stammt.
    "batterieradio_anteil": 0.25,
    # (bis 17.12.2026 gab es hier "reichweite_ohne_netz" = 0.3; ersetzt durch die Warnkanäle)
    # --- Compound Event 2: Kältewelle als zweite Krise (Winterszenario) ---
    # ALLE Werte sind gesetzte Annahmen (nicht erhoben). Mechanismus: Ohne Strom fallen bei
    # den meisten Haushalten Heizung und Warmwasser aus (Umwälzpumpe, Steuerung). Bei Frost
    # kühlen Wohnungen aus. Wer KEINE Heizung ohne Strom hat (heizung_ohne_strom = 0, z. B.
    # kein Kaminofen), sucht eher eine Wärmestube auf oder fährt zu Verwandten. Kälte,
    # Glätte und improvisiertes Heizen (Kohlenmonoxid!) erhöhen den Arztbedarf.
    # SEIT NACHTRAG 8 (17.12.2026): INNENTEMPERATUR je Haushalt statt Kälte-Sprung.
    # Fast alle Heizungen (auch Gas und Öl) brauchen Strom für Pumpe und Steuerung. Darum
    # kühlt jede Wohnung ab Stunde 0 aus (Newtonsche Abkühlung):
    #     T_innen(h) = T_außen + (T_innen(h−1) − T_außen) · exp(−1 / τ)
    # τ (Zeitkonstante des Gebäudes) streut je Haushalt zwischen tau_min und tau_max
    # (Altbau schnell, gedämmter Neubau langsam). Wer ohne Strom heizen kann
    # (heizung_ohne_strom = 1, z. B. Kaminofen), hält heizung_ohne_strom_temperatur.
    # ALLE Werte sind ANNAHMEN, grob plausibel (bei 5 °C außen nach 24 h etwa 15–17 °C,
    # nach 72 h etwa 10–14 °C; Spiel: 20 °C -> 8 °C, Halbwertszeit 30 h). Zur Einordnung: TAB-Bericht zum großflächigen Stromausfall
    # (Petermann et al. 2011) – Angaben vor Veröffentlichung prüfen.
    # Die Zahlen hier sind nur Rückfallwerte: Beim Import überschreibt
    # szenario_datei_laden() sie mit daten/szenario.json (gemeinsam für ABM, Spiel, Survey).
    "temperatur_aussen": 3.0,   # Außentemperatur tagsüber (°C)
    "temperatur_aussen_nacht": 0.0,   # nachts (°C)
    "tag_von_uhr": 8, "tag_bis_uhr": 17,   # Januar: hell etwa 8–17 Uhr
    "temperatur_start": 20.0,   # Innentemperatur zu Beginn (°C)
    "tau_min": 60.0, "tau_max": 150.0,   # Stunden, gleichverteilt je Haushalt
    "heizung_ohne_strom_temperatur": 18.0,
    # Wirkung der Kälte über den "Kältegrad" g = (warm_schwelle − T_innen) / (warm_schwelle −
    # kalt_schwelle), begrenzt auf 0 … 2: 0 bei ≥ 16 °C, 1 bei 12 °C, 2 bei ≤ 8 °C.
    "warm_schwelle": 16.0, "kalt_schwelle": 12.0,
    # Kältewelle: senkt die Außentemperatur ab kaelte_ab -> Wohnungen kühlen schneller aus
    "kaelte_ab": None,          # Stunde, ab der die Kältewelle beginnt (None = keine)
    "kaelte_temperatur_aussen": -8.0,          # tagsüber in der Kältewelle
    "kaelte_temperatur_aussen_nacht": -12.0,   # nachts ("Frost bis −12 °C" wie Spiel/Survey)
    # Die folgenden Größen gelten jetzt je Einheit Kältegrad (bis Nachtrag 7: fest ab kaelte_ab)
    "kaelte_verbrauch": 1.25,   # Verbrauch × (1 + 0,25 · min(g, 1)) (Warmessen, Kerzen, Batterien)
    "kaelte_schwere": 0.5,      # Bedrohung + 0,5 · min(g, 1) (in SD des PMT-Bedrohungsindex)
    "kaelte_arzt_bonus": 0.3,   # Zusatznutzen Apotheke/Arzt × Kältegrad unter kalt_schwelle
                                # (Unterkühlung, Kohlenmonoxid beim improvisierten Heizen)
    "kaelte_waerme_bonus": 0.5,   # Zusatznutzen Anlaufstelle (Wärmestube) × g
    # (kalibriert: bei 1.0 ist die Wärmestube schon ohne sozialen Einfluss überlastet)
    "kaelte_abreise_bonus": 0.6,  # Zusatznutzen gebiet_verlassen × g.
    # ANNAHME ohne Datengrundlage (seit 17.12.2026 0,6 statt 0,3): Wer bei Frost nicht heizen
    # kann, fährt eher zu Verwandten. Die Größe ist frei gewählt; plausibel ist etwa 0 … 1.
    # Gehört in eine Vignette ("Würden Sie bei Frost zu Verwandten fahren?"), siehe Codebook.
    # --- Service-Abhängigkeiten (inspiriert vom DLR-Projekt PreKris, siehe ABHAENGIGKEITEN) ---
    # Anteil der Kapazität eines Services, dessen Standorte Notstrom haben. 1.0 = alle.
    # STANDARD: 1.0 überall, d. h. wie bisher arbeiten alle Services im Ausfall weiter.
    # Die Szenarien mit Notstrom-Lücke setzen hier kleinere Werte (07_abhaengigkeiten.py).
    "notstrom_anteil": {"einkaufen": 1.0, "tanken": 1.0, "apotheke_arzt": 1.0, "anlaufstelle": 1.0},
    # Welcher Teil der Kapazität OHNE Strom noch geht (Annahme): Supermarkt mit Barverkauf
    # und Taschenlampe 30 %, Zapfsäulen ohne Strom 0 %, Apotheke mit Papier-Rezept 20 %,
    # Anlaufstelle (Feuerwehrhaus, Gemeindezentrum) 50 %.
    "rest_ohne_strom": {"einkaufen": 0.3, "tanken": 0.0, "apotheke_arzt": 0.2, "anlaufstelle": 0.5},
    "notstrom_stunden": None,   # so lange reicht der Diesel für Notstrom (None = unbegrenzt);
                                # danach fällt auch die Notstrom-Kapazität weg (Kaskade)
    "diesel_nachschub": [],     # diese Services werden nachgetankt (Diesel unbegrenzt)
    # Notruf hängt vom Mobilfunk ab: Ohne Netz muss man für einen Notruf zur Anlaufstelle.
    "netz_anlaufstelle_bonus": 0.5,  # Zusatznutzen für die Anlaufstelle, solange das Netz weg ist
    # Arzt und Apotheke sind ohne Netz telefonisch nicht erreichbar (keine Telefon-Sprechstunde,
    # keine Rückfrage, ob das Medikament da ist) -> mehr Menschen gehen persönlich hin.
    "netz_arzt_bonus": 0.5,     # Zusatznutzen für Apotheke/Arzt, solange das Netz weg ist (Annahme)

    # --- PADM: Warnkanäle (seit 17.12.2026). Welche Kanäle die Behörden nutzen ...
    "warnkanaele": ["app", "cb", "radio", "batterieradio", "sirene", "social"],
    # ... und wie wahrscheinlich eine Warnung pro Stunde über einen Kanal ankommt, den der
    # Agent hat und der funktioniert (ANNAHME, nicht erhoben):
    #   app, cb, social – nur mit Mobilfunk;  radio – Netzradio geht ohne Strom nicht,
    #   deshalb nur als Autoradio (Agent mit Auto);  batterieradio – immer;
    #   sirene – nur in der Stunde der Warnung, wo sie hörbar ist;
    #   nachbarn – Mundpropaganda: Wahrscheinlichkeit × Anteil der Nachbarn, die schon gewarnt sind
    "empfang_pro_stunde": {"app": 0.9, "cb": 0.95, "radio": 0.3, "batterieradio": 0.3,
                           "sirene": 0.8, "social": 0.4, "nachbarn": 0.3},
    "sirene_verstehen_faktor": 0.3,  # Sirene allein: Verstehens-Wahrscheinlichkeit × 0,3
                                     # (sie alarmiert, sagt aber nicht, was zu tun ist)
    # --- Reaktionen (Annahmen dazu, wie sich eine gewählte Reaktion auswirkt) ---
    "unklar_info_bonus": 1.0,   # beachtet, aber nicht verstanden -> Zusatznutzen "informieren"
    "info_dauer": 2,            # so viele Stunden kostet die Informationssuche (kein Losgehen)
    "info_aufwand": 0.25,       # eine Auskunft an der Anlaufstelle braucht ein Viertel der Zeit
                                # eines Anliegens (Notruf, Wärmestube) -> 4 Auskünfte je Platz
    # Seit Review 2: WIE OFT und WIE FRÜH Hortende und Verdrängende losgehen, steckt in den
    # geschätzten Reaktions-Koeffizienten des Hazardmodells (reaktion_horten usw.). Die
    # früheren Hort-/Verdräng-Phasen (horten_p, horten_stunden, horten_ruhe,
    # verdraengen_stunden) sind entfernt, weil sie das doppelt zählten (Review 2, K4).
    # Geblieben sind zwei ANNAHMEN zur MENGE eines Hortkaufs (nicht erhoben):
    "horten_extra_tage": 3.0,   # Hortkauf: so viele Tage Vorrat ZUSÄTZLICH zum normalen Nachkauf
    "horten_tanken_anteil": 0.3,  # Anteil der Hortkäufe an der Tankstelle (nur mit Auto)
    "verdraengen_arzt_bonus": 0.5,  # Notfall nach Verdrängen: häufiger Apotheke/Arzt
    # Umweltreiz wie in der Vignette (seit Review 2, mit dem Methodik-Thread abgestimmt):
    # umwelt = 1, wenn Supermarkt ODER Tankstelle wegen des Ausfalls geschlossen bzw. stark
    # eingeschränkt sind: Strom-Kapazität unter dieser Schwelle (Anteil der normalen) oder
    # ausverkauft. Normale Nachtschließung und Schlangen zählen NICHT (Schlangen wirken über
    # die Nachbarn). Ersetzt "umwelt_schwelle" (Kritikalität > 1,5).
    "umwelt_kapazitaet_schwelle": 0.5,
    "umwelt_services": ["einkaufen", "tanken"],
    # --- Förderer und Hindernisse ---
    "geraet_akku_stunden": 8,   # so lange hält der Akku eines medizinischen Geräts
    "strom_geraet_bonus": 2.0,  # danach: Zusatznutzen Anlaufstelle (Strom/Notstrom dort)
    # --- Tagesrhythmus und Öffnungszeiten (seit 17.12.2026, alle Werte ANNAHMEN) ---
    # Aus-Schalter: startzeit_uhr = None -> kein Tagesrhythmus, alles rund um die Uhr offen.
    "startzeit_uhr": 7,         # Uhrzeit in Stunde 1 (Stromausfall beginnt um 6 Uhr)
    "nacht_von": 22,            # Nacht: 22 bis 7 Uhr ...
    "nacht_bis": 7,
    "nacht_faktor": 0.15,       # ... dann ist die Rate loszugehen × 0,15 (auch im Notfall:
                                # man wartet bis zum Morgen). 1 = kein Unterschied.
    # Öffnungszeiten [auf, zu) in Uhr; None = rund um die Uhr. Außerhalb bleibt der Anteil
    # `geschlossen_rest` der Kapazität (Notdienst-Apotheke, ärztlicher Bereitschaftsdienst).
    "oeffnungszeiten": {"einkaufen": [7, 21], "tanken": [6, 22], "apotheke_arzt": [8, 20],
                        "anlaufstelle": None},
    "geschlossen_rest": {"einkaufen": 0.0, "tanken": 0.0, "apotheke_arzt": 0.2, "anlaufstelle": 1.0},
    # --- Ruhezeit nach der Versorgung abhängig vom Vorrat (ANNAHME) ---
    # Ruhe = Anteil × Vorrat (Stunden) nach dem Einkauf, begrenzt auf [ruhe_min, ruhe_max],
    # mit zufälliger Streuung ± ruhe_streuung. Aus-Schalter: ruhe_anteil_vorrat = None
    # -> feste Ruhezeit ruhe_nach_versorgung wie bisher.
    "ruhe_anteil_vorrat": 0.3,  # erst wenn knapp ein Drittel des neuen Vorrats verbraucht ist
    "ruhe_min": 8,
    "ruhe_max": 36,
    "ruhe_streuung": 0.25,
    # --- Lagerbestände (ANNAHME) ---
    # Wie viele Bedienungen jeder Service ohne Nachlieferung insgesamt leisten kann, je
    # 2.500 Einwohner (wie `kapazitaet`); None = unbegrenzt (= altes Verhalten).
    # Eine Bedienung verbraucht 1 Einheit, ein Hortkauf 1 + horten_extra_tage / nachkauf_tage.
    # LEERES LAGER: Kapazität 0 ("ausverkauft"). Wer dort ansteht, geht unversorgt heim
    # (Spalte abgewiesen_<a>) und versucht es nach ruhe_nach_aufgeben wieder; der Service
    # gilt als eingeschränkt (Umweltreiz); in der Zielwahl hat er den Malus
    # ausverkauft_malus (es spricht sich herum). Nachlieferung pro Tag um 6 Uhr bzw. alle 24 h.
    # Gewählt so, dass das Standard-Szenario in 72 h gut 80 % des Bestands verbraucht und
    # Stress (mehr sozialer Einfluss, Horten, Kälte) die Regale am 3. Tag leeren kann.
    "lager": {"einkaufen": 2000, "tanken": 1300, "apotheke_arzt": 1000, "anlaufstelle": None},
    "nachlieferung_pro_tag": {"einkaufen": 0, "tanken": 0, "apotheke_arzt": 0, "anlaufstelle": 0},
    "ausverkauft_malus": 3.0,
    # --- Nutzen der Warnung (ANNAHME) ---
    # a) Lenkung: Wer die Warnung VERSTANDEN hat, weiß, wo Hilfe ist (Notdienst-Apotheke,
    #    Anlaufstelle) -> Zusatznutzen in der Zielwahl ...
    "warnung_lenkung": {"apotheke_arzt": 0.3, "anlaufstelle": 0.5},
    #    ... und meidet Services, die in der Vorstunde überlastet (K > 1) oder geschlossen waren.
    "warnung_stau_malus": 1.0,
    # b) Die Stadt stockt mit der Warnung Kapazität auf (Notfall-Infopunkte, mehr Personal),
    #    wirksam `warnung_kapazitaet_vorlauf` Stunden nach der Warnung. 1 = keine Änderung.
    # Wann die Aufstockung beginnt: "warnung" (mit der Warnung), None (nie) oder eine Stunde
    # (auch ohne Warnung). Trennt den Kapazitätseffekt vom Verhaltenseffekt der Warnung.
    "aufstockung_ab": "warnung",
    "warnung_kapazitaet": {"einkaufen": 1.0, "tanken": 1.0, "apotheke_arzt": 1.0, "anlaufstelle": 2.0},
    "warnung_kapazitaet_vorlauf": 6,
    # Aus-Schalter für a) und b): warnung_lenkung = {}, warnung_stau_malus = 0,
    # warnung_kapazitaet = alle 1.0.
    # --- Hebel für Szenarien (Standard: 0 = keine Änderung) ---
    "kampagne_bewaeltigung": 0.0,  # Kampagne im Vorfeld: Bewältigung + x SD
    "kampagne_vorrat_tage": 0.0,   # Kampagne im Vorfeld: Vorrat + x Tage
    "vertrauen_verschiebung": 0.0,  # Vertrauen in Behörden + x Skalenpunkte (Bereich −2 … +2)
    # --- Schalter Version 2 (Paket V2, seit 18.12.2026) ---
    # Grundsatz: Jeder V2-Mechanismus hat einen Schalter, dessen Standard das Verhalten von
    # Version 1 (Git-Tag v1.0) ist. Mit allen Standards rechnet abm.py bitgleich wie v1.0;
    # das prüft tests/test_v1_gleichheit.py. Ein ausgeschalteter Mechanismus darf auch keine
    # Zufallszahlen ziehen, sonst verschiebt sich der Zufallsstrom und alles danach ändert sich.
    # Übersicht mit Begründung: V2_SCHALTER unten und daten/szenario.json → "schalter".
    "mast_redundanz": False,       # Mast = Zelle mit k Standorten; an, wenn ≥ 1 Standort läuft
    # Paket 2b – Winter-Kopplungen (Strukturschalter S). Nur wirksam in der Kältewelle; jede
    # Stärke ist eine ANNAHME mit Spanne (daten/szenario.json → faktoren_v2 → S).
    "winter_kopplungen": False,
    "kaelte_akku_faktor": 1.5,       # Handy-Akku: Verbrauch × (1 + 0,5 · Kältegrad) in kalter Wohnung
    "kaelte_mast_faktor": 0.8,       # Mast-USV/Aggregate: Anteil laufender Masten × 0,8 bei Frost
    "kaelte_akut_faktor": 1.5,       # Akutfälle (Stürze, CO, Kerzen): Rate × (1 + 0,5 · Kältegrad)
    "pflege_kaelte_akut_faktor": 3.0,  # Pflegebedürftige: Akutrate zusätzlich × (1 + 2 · Kältegrad)
    "leitung_frost_temperatur": 6.0,   # Innentemperatur (°C), ab der die Wasserleitung einfriert
    # Paket 2b – Feuerwehr als geteilte Ressource (KRITIS G4, Faktor F): Die Kräfte am Leuchtturm
    # sind dieselben, die zu Einsätzen fahren. Gebundene Kräfte fehlen am Leuchtturm und in der
    # Wärmestube.
    "feuerwehr_geteilt": False,
    "kraefte_kapazitaet": 3.25,      # Anliegen je Stunde und Kraft (je 2.500 Ew.; 4 Kräfte = 13)
    "feuerwehr_bindung": 0.5,        # Kräfte je Leuchtturm im Einsatz gebunden (Grundlast)
    "feuerwehr_kaelte_bindung": 1.0, # zusätzlich in der Kältewelle (nur mit winter_kopplungen)
    "feuerwehr_mindest_kraefte": 0.5,  # so viel bleibt mindestens am Leuchtturm (Ehrenamt, Verwaltung)
    "feuerwehr_je_einsatz": 0.5,     # Gegencheck 2b: Kräfte je offenem Einsatz (je 2.500 Ew.) in dieser Stunde
    # Paket 2b – KRITIS Gesundheit (G1 Kliniken, G2 Pflegeheime, G5 Dialyse; Daten:
    # st_augustin/daten/kritis.json von F). Alle Werte ANNAHMEN mit Spanne (szenario.json → kritis_v2).
    "kritis_gesundheit": False,
    "rd_referenz_dauer": 1.0,        # V1: ein Einsatz bindet einen RTW 1 h; rettungsdienst_pro_stunde
                                     # wird zu RTW-Stunden je Stunde (0,5 je 2.500 Ew.)
    "rd_uebergabe_min": 30.0,        # Versorgung vor Ort + Übergabe in der Klinik (Minuten)
    "kinderklinik_nur_kinder": True, # Asklepios: nur unter 18; Erwachsene zur nächsten Notaufnahme
    "kritis_heime": False,           # G2 Pflegeheime (seit Gegencheck 2b eigener Schalter)
    "heim_vorrat_tage": 7.0,         # Pflegeheime halten Lebensmittel, Wasser, Medikamente vor
    "heim_tau_faktor": 1.5,          # großer Baukörper kühlt langsamer aus (τ × 1,5)
    "dialyse_anteil": 0.0011,        # Dialysepatienten je Einwohner (ca. 95.000 in D. / 83 Mio.)
    "dialyse_intervall": 56.0,       # Stunden zwischen zwei Sitzungen (3× je Woche)
    "dialyse_toleranz": 24.0,        # so lange nach dem Termin, bis aus der verpassten Sitzung ein Akutfall wird
    # Paket 2b – soziales Netz (raum["netz"] der Bevölkerung, lade_fuer_abm(netz=True)).
    # Alle Raten sind ANNAHMEN mit Spanne (szenario.json → netz_v2).
    "netz_v2": False,                # Hauptschalter: Netz statt k = 8 räumlicher Nachbarn
    "komplexe_ansteckung": False,    # Hinweisreiz Nachbarn erst ab ansteckung_min_kontakte Kontakten
    "ansteckung_min_kontakte": 2,
    "netz_haus_rate": 0.5,           # Warnung im selben Haus: je Stunde, wenn jemand im Haus gewarnt ist
    "netz_telefon_rate": 0.3,        # Familie/Bekannte weiter als 1 km: Anruf/Nachricht (nur mit Netz beidseitig)
    "netz_gruppe_rate": 0.3,         # digitale Nachbarschaftsgruppe (nur mit Netz und Akku)
    "geruechte_anteil": 0.0,         # Anteil der Netz-Warnungen mit falschem Inhalt (nur Sensitivität)
    "hilfe_rate_tag": 0.3,           # Gegencheck 2b: je BEDÜRFTIGEM Haushalt mit Helfer, Wahrscheinlichkeit für Hilfe je Tag
    "hilfe_stunden_tag": 14,         # auf so viele Tagstunden verteilt
    "hilfe_schwelle_tage": 2.0,      # helfen kann, wer selbst noch mehr als so viel Vorrat hat
    "hilfe_menge_h": 24.0,           # eine Hilfe deckt so viele Stunden Vorrat/Wasser einer Person
    "hilfe_budget_h": 48.0,          # so viele Personenstunden (Essen + Wasser) gibt ein Haushalt insgesamt ab
    "hilfe_budget_faktor": 1.0,      # Faktor N: 0,5 = halbiertes Budget
    "nachsehen_rate_tag": 0.5,       # Gegencheck 2b: je älterem Haushalt mit Kontakt, Wahrscheinlichkeit für einen Besuch je Tag
    "nachsehen_alter": 75,
    "nachsehen_abstand_h": 24,       # nach einem Besuch wieder frühestens nach so vielen Stunden
    "pflegedienst_besuch_h": 24,     # ambulant Gepflegte brauchen einen Besuch je so viele Stunden
    "pflegedienst_sprit_h": 48,      # bis dahin fahren die Dienste voll, danach reicht der Sprit nur teilweise
    "pflegedienst_rest": 0.5,        # Anteil der Touren ohne Nachtanken
    # Paket 2c (Kettenprüfung V2): Maße, Vorrang, Leitungsfrost, Tank, Festnetz. Standard = V1/2b.
    "y1_kaelte_grad": 1.0,           # Mangel „ausgekühlt“ ab Kältegrad (1 = unter 12 °C wie 2a; 2 = unter 8 °C)
    "y1_info": "empfangen",          # Mangel „ohne Information“: "empfangen" (2a) | "und_anlauf" (nicht gewarnt UND kennt keine Anlaufstelle)
    "notruf_vorrang": False,         # schwerer Fall am Leuchtturm: Notruf beim Eintreffen, nicht erst nach Bedienung
    "leitung_frost_modus": "innen",  # "innen" (2b: nur Raumtemperatur) | "frostsumme" (Raum UND Frost-Gradstunden außen)
    "leitung_frost_gradstunden": 200.0,  # Summe der Kelvin-Stunden unter 0 °C außen, ab der Leitungen frieren können
    "tank_modul": False,             # Tankfüllstand je Haushalt; Abreise braucht genug Sprit, sonst erst tanken
    "tank_genug_anteil": 0.6,        # Anteil der Auto-Haushalte mit genug Sprit für die Fahrt zu Verwandten
    "festnetz_usv_anteil": 0.0,      # Anteil Haushalte, deren Festnetz ohne Strom geht (Notruf von zu Hause)
    # Paket 2d (report/feuerwehr_pflege_modellierung.md): Einsatzkräfte knapp machen. Alles ANNAHMEN
    # mit Spanne (szenario.json → kraefte_v2). Standard aus = Stand 2c.
    "einsatz_arten": False,          # schwere Notfälle aus der Grundrate des Rettungsdienstes statt aus der Akutrate
    "notfall_je_1000_jahr": 88.3,    # Notfälle je 1.000 Ew. und Jahr (Bundesschnitt, RDBP Rhein-Sieg 2023)
    "notfall_ausfall_faktor": 2.0,   # Mehr Notfälle im Ausfall (Berlin 2026 ≈ 4× alle FW-Einsätze; Spanne 1–4)
    "geraet_einsatz": True,          # mit einsatz_arten: leerer Geräteakku (O2, Beatmung) = Notfall der Klasse RD1
    "geraet_akku_min_h": 4, "geraet_akku_max_h": 24,  # mit einsatz_arten: Akkulaufzeit je Gerät gleichverteilt
    "geraet_ersatz_anteil": 0.5,     # Anteil mit Ersatzakku bzw. O2-Flasche (verdoppelt die Laufzeit; Spanne 0,3–0,8)
    "geraet_lebenserhaltend_anteil": 0.03,  # Anteil der Geräte-Nutzer mit lebenserhaltendem Gerät (Berlin 2026: 40 O2-Einsätze
                                     # je 100.000 Ew. in 104 h ≈ 22 für Sankt Augustin; Spanne 0,01–0,1)
    "rd_pool": False,                # Rettungsdienst als ganzzahliger RTW-Pool mit Bindungszeit und Vorrang
    "rtw_tag": 4, "rtw_nacht": 3,    # RTW der Wache Sankt Augustin (Annahme; RDBP Anlage B.16 prüfen; Spanne 2–6)
    "rtw_verstaerkung": 2,           # zusätzliche RTW (Kreis, Hilfsorganisationen) ab rtw_verstaerkung_ab_h
    "rtw_verstaerkung_ab_h": 6,
    "rd_anfahrt_min": 8.0,           # Anfahrt zum Patienten (Hilfsfrist 8 min, RDBP)
    "rd_versorgung_min": 20.0,       # Versorgung vor Ort
    "fahrzeit_faktor_ausfall": 1.25, # Ampeln aus, Dunkelheit (Spanne 1,0–1,5)
    "rd_transporte_je_h_100k": 1.3, # Verlegungen/Krankentransporte, die RTW binden (Berlin 2026: 136 in 104 h
                                     # für ≈ 100.000 Ew.; Spanne 0,5–2,6), ohne Patient im Modell
    "rd_transport_dauer_h": 1.5,     # Bindung je Transport (Laden, Fahrt, Übergabe, Rückfahrt; Spanne 1–2,5)
    "rtw_sprit_h": 24,               # so lange reicht der Tank ohne Tankstelle; danach rtw_ohne_sprit
    "rtw_ohne_sprit": 0.8,           # Anteil einsatzbereiter RTW ohne öffentliche Tankstelle (eigene Reserve)
    "fw_pool": False,                # Feuerwehr als gemeinsamer Personalpool mit Vorrangfolge
    "fw_kraefte_je_2500": 11.0,      # Einsatzkräfte (BF/FF + Hilfsorganisationen) je 2.500 Ew. (Spanne 7–18)
    "fw_betroffen": 0.2,             # selbst betroffen/nicht erreichbar (Spanne 0,1–0,3)
    "fw_alarm_h": 2,                 # bis alle Verfügbaren da sind (ohne Mobilfunk doppelt so lange)
    "fw_schicht_ab_h": 24,           # ab dann 24/7-Betrieb: nur die Hälfte gleichzeitig im Dienst
    "fw_brand_je_h_100k": 0.5,       # Brand/CO-Einsätze je Stunde und 100.000 Ew. (steigt mit dem Kältegrad)
    "fw_kraefte_je_brand": 6.0, "fw_brand_dauer_h": 1.5,
    "fw_notstrom_heime_ab_h": 12,    # ab dann versorgt die Feuerwehr Heime ohne Notstrom (Berlin: Heime in 72 h)
    "fw_kraefte_je_heim": 1.0,       # dauernd gebunden (Aggregat, Betanken)
    "fw_aggregat_diesel_h": 24,      # so lange reicht der Diesel eines Aggregats ohne Nachschub (Spanne 12–48)
    "fw_aggregat_ausfall_h": 0.01,
    "fw_diesel_nachschub": True,     # BOS bringen Diesel zu den Heim-Aggregaten (Tankwagen/Kanister aus eigener Reserve)
    "fw_diesel_kraefte_je_heim": 0.5,  # dafür dauerhaft gebundene Kräfte je versorgtem Heim (Spanne 0,25–1)   # Ausfallwahrscheinlichkeit je Aggregat und Stunde (Spanne 0–0,05)
    "fw_aufzug_kraefte": 1.0,        # technische Hilfe (Aufzüge) je 2.500 Ew. in den Stunden 1–3
    "pflege_v3": False,              # Pflegedienst mit Personal, Ausfall, Sprit, Mobilfunk, Triage und Folgen
    "pflege_besuche_je_kraft_tag": 10.0,  # Besuche je Pflegekraft und Tag im Normalbetrieb (Spanne 6–14)
    "pflege_reserve": 0.15,          # Personal über dem Normalbedarf
    "pflege_betroffen": 0.2,         # selbst betroffen (Spanne 0,1–0,3)
    "pflege_kinder_ab_h": 24,        # Kita/Schule zu: Anteil pflege_kinder fehlt
    "pflege_kinder": 0.1,
    "pflege_erschoepfung_ab_h": 48, "pflege_erschoepfung": 0.85,
    "pflege_mehraufwand": 0.25,      # längere Besuche im Ausfall (Treppen, Dunkelheit, kein Wasser; Spanne 0–0,5)
    "pflege_mehraufwand_kaelte": 0.25,  # zusätzlich × mittlerer Kältegrad der Klienten
    "pflege_ohne_netz": 0.8,         # Effizienz ohne Mobilfunk (keine Umplanung) bei 0 % Netz
    "pflege_p3_intervall_h": 48,     # Triage: P3-Besuche dürfen gestreckt werden
    "pflege_spaet_p1_h": 6, "pflege_spaet_p23_h": 12,  # „verpasst“ je Klient ab so viel Verspätung
    # Präregistrierung V2, Abschnitt 7.5: Platzhalter-Test gegen den Zirkelschluss. Zahl der
    # Pseudogruppen in G1-Größe, zufällig aus G1 ∪ Mitte (0 = aus). Nur zusätzliche Ausgabe.
    "platzhalter_gruppen": 0,
    # Modul B „Herdenschutz durch Vorsorge“ (Präreg V2, 7.4; report/szenario_design_v2.md 5b).
    # None = aus (V2 bitgleich). Sonst Vorsorgequote α (0–1) der NICHT festgehaltenen Haushalte.
    "modul_b_alpha": None,
    "modul_b_arm": 1,                # 1: G1 fest auf R0-Status; 2: alle Haushalte mit G1–G4 fest
    "modul_b_verteilung": "gleich",  # gleich / geklumpt / rand
    "modul_b_wege_aus": [],          # Teilmenge von ["kapazitaet", "hilfe", "information"]
    "modul_b_buendel": "alles",      # alles / nur_vorraete / nur_information
    # Neigung zur Vorsorge (geklumpt): Logit-Gewichte, alle ANNAHMEN mit Spanne in szenario.json
    "modul_b_gewichte": {"auto": 0.5, "alter_10j": 0.1, "hh_groesse": 0.2, "eigentuemer": 0.7,
                         "zelle_sd": 1.0},
}

# Beschreibung aller V2-Schalter: Name → (V1-Standard, Bedeutung). Für Doku und Lauf-Manifest.
# Schalter der Bevölkerung (Laden der Agenten) stehen in BEVOELKERUNG["lader"].
V2_SCHALTER = {
    "mast_redundanz": (False, "Mit raum['mast_gewicht'] = Zahl der Standorte k je Mast: Die Netzkurve gilt je "
                              "Standort, ein Mast läuft mit p = 1 − (1 − p_netz)^k (Redundanz dichter Zellen). "
                              "Aus = V1: ein Zug je Mast mit p_netz."),
    "winter_kopplungen": (False, "Strukturschalter S: In der Kältewelle (1) leeren sich Handy-Akkus in kalten "
                                 "Wohnungen schneller, (2) laufen weniger Masten, (3) gibt es mehr Akutfälle, "
                                 "(4) bei Pflegebedarf deutlich mehr, (5) frieren Leitungen in ausgekühlten "
                                 "Wohnungen ein (kein Leitungswasser mehr) und (6) bindet die Feuerwehr mehr "
                                 "Kräfte (nur mit feuerwehr_geteilt). Aus = V1."),
    "netz_v2": (False, "Soziales Netz der Bevölkerung (Schichten Haus, Nachbarn, Familie, Bekannte, "
                        "Pflegedienste, digitale Gruppen): Warnung über das Netz, Nachbarschaftshilfe mit "
                        "Budget, Nachsehen bei Älteren, Pflegedienst mit Kapazität, Abreise nur mit Ziel. Aus = V1."),
    "komplexe_ansteckung": (False, "Hinweisreiz Nachbarn zählt erst ab 2 Kontakten, die losgegangen sind "
                                   "(Centola & Macy 2007). Nur mit netz_v2."),
    "kritis_gesundheit": (False, "KRITIS G1/G5: Rettungsdienst fährt Kinder in die Kinderklinik, Erwachsene in die "
                                 "nächste Notaufnahme außerhalb (Fahrzeit bindet RTW-Stunden); Dialysepatienten "
                                 "brauchen alle 56 h eine Sitzung in Siegburg (mit Auto erreichbar, sonst nach 24 h "
                                 "Akutfall). Aus = V1."),
    "notruf_vorrang": (False, "Schwerer Akutfall in der Schlange am Leuchtturm: Notruf sofort per Funk (Vorrang), "
                              "nicht erst nach der Bedienung. Aus = V1."),
    "tank_modul": (False, "Tankfüllstand je Auto-Haushalt: nur ein Teil hat genug Sprit für die Abreise; die "
                          "übrigen müssen erst tanken (Tankstelle offen und Lager) oder bleiben. Aus = V1."),
    "einsatz_arten": (False, "Schwere Notfälle aus der Grundrate (88,3/1.000/Jahr × Ausfallfaktor), stromabhängige "
                             "Geräte mit leerem Akku als eigener Notfall (RD1). Aus = schwere Fälle aus der Akutrate."),
    "rd_pool": (False, "Rettungsdienst als RTW-Pool (Zahl tags/nachts, Verstärkung, Bindungszeit aus Anfahrt, "
                       "Versorgung, Fahrt zur Klinik, Übergabe, Rückfahrt; Vorrang RD1; Sprit-Gatter). Braucht kritis_gesundheit."),
    "fw_pool": (False, "Feuerwehr als Personalpool mit Vorrangfolge: Brand/CO, Notstrom für Heime, Leuchtturm, technische "
                       "Hilfe. Der Leuchtturm bekommt den Rest; er bestimmt Kapazität und Notrufannahme. Ersetzt feuerwehr_geteilt."),
    "pflege_v3": (False, "Pflegedienst mit Personal (Ausfall, Kinder, Erschöpfung), Sprit-Gatter, Mobilfunk, Mehraufwand, "
                         "Triage P1–P3; Besuch bringt Medikamente, Geräte-Akku, Wärmestube; verpasst je Klient. Braucht netz_v2."),
    "kritis_heime": (False, "KRITIS G2: Pflegeheim-Bewohner (pflegeart 4) werden vom Heim versorgt (Heimlager), gehen "
                            "nicht los, Notruf über das Personal, das Heim kühlt ohne Notstrom langsamer aus. Aus = V1."),
    "feuerwehr_geteilt": (False, "KRITIS G4: Leuchtturm-Kapazität und Wärmestube schrumpfen um die Kräfte, die "
                                 "im Einsatz gebunden sind (Grundlast, mit S zusätzlich in der Kälte). Aus = V1."),
}

# Gemeinsame Szenariowerte (Temperaturen) aus daten/szenario.json übernehmen
szenario_datei_laden(STANDARD_SZENARIO)

# Service-Abhängigkeiten als kleine, lesbare Tabelle (für Demo, README und 07_abhaengigkeiten.py).
# Service -> hängt ab von -> Wirkung im Modell -> Parameter in STANDARD_SZENARIO.
# Inspiriert von den Service-Abhängigkeitsmodellen im DLR-Projekt PreKris (Projektbeschreibung,
# kontext/lichte_forschung.md); KEIN Nachbau, alle Werte sind gesetzte Annahmen.
ABHAENGIGKEITEN = [
    {"service": "tanken", "haengt_ab_von": "Strom (Zapfsäulen, Kasse)",
     "wirkung": "ohne Notstrom keine Kapazität", "parameter": "notstrom_anteil, rest_ohne_strom"},
    {"service": "tanken", "haengt_ab_von": "Diesel für Notstrom",
     "wirkung": "nach notstrom_stunden fällt auch die Notstrom-Kapazität weg (Kaskade)",
     "parameter": "notstrom_stunden"},
    {"service": "apotheke_arzt", "haengt_ab_von": "Strom (Kühlung, Kasse, E-Rezept)",
     "wirkung": "ohne Notstrom nur Rest-Kapazität", "parameter": "notstrom_anteil, rest_ohne_strom"},
    {"service": "einkaufen", "haengt_ab_von": "Strom (Kasse, Kartenzahlung, Kühlung)",
     "wirkung": "ohne Notstrom nur Barverkauf", "parameter": "notstrom_anteil, rest_ohne_strom"},
    {"service": "anlaufstelle", "haengt_ab_von": "Mobilfunk (Notruf)",
     "wirkung": "ohne Netz mehr Nachfrage, weil Notrufe nur dort möglich sind",
     "parameter": "netz_anlaufstelle_bonus"},
    {"service": "apotheke_arzt", "haengt_ab_von": "Mobilfunk (Telefon-Sprechstunde)",
     "wirkung": "ohne Netz gehen mehr Menschen persönlich hin", "parameter": "netz_arzt_bonus"},
    {"service": "Heizung (Haushalte)", "haengt_ab_von": "Strom (Umwälzpumpe, Steuerung)",
     "wirkung": "bei Frost: Wärmestube oder Abreise, wer ohne Strom nicht heizen kann",
     "parameter": "kaelte_waerme_bonus"},
    {"service": "Warnung", "haengt_ab_von": "Mobilfunk (App, Cell Broadcast, soziale Medien)",
     "wirkung": "ohne Netz nur noch Batterie-/Autoradio, Sirene, Nachbarn", "parameter": "warnkanaele, empfang_pro_stunde"},
    {"service": "gebiet_verlassen", "haengt_ab_von": "tanken",
     "wirkung": "Abreisende mit Auto tanken oft vorher -> zusätzliche Last an der Tankstelle",
     "parameter": "abreise_tanken_anteil"},
]


def stromfaktor(sz, a, h):
    """Anteil der Kapazität von Service a, der in Stunde h trotz Stromausfall geht:
        Notstrom-Anteil × (1, solange der Diesel reicht, sonst Rest) + (1 − Notstrom-Anteil) × Rest
    Mit den Standardwerten (Notstrom-Anteil 1, Diesel unbegrenzt) ist das 1."""
    anteil = sz["notstrom_anteil"][a]
    rest = sz["rest_ohne_strom"][a]
    diesel_da = (sz["notstrom_stunden"] is None or h <= sz["notstrom_stunden"]
                 or a in sz.get("diesel_nachschub", []))
    return anteil * (1.0 if diesel_da else rest) + (1 - anteil) * rest


def uhrzeit(sz, h):
    """Uhrzeit (0–23) in Stunde h; None, wenn es keinen Tagesrhythmus gibt."""
    if sz.get("startzeit_uhr") is None:
        return None
    return (sz["startzeit_uhr"] + h - 1) % 24


def aussentemperatur(sz, h, kaelte):
    """Außentemperatur in Stunde h (°C): Tag- oder Nachtwert, in der Kältewelle kälter.
    Ohne Tagesrhythmus (startzeit_uhr = None) gilt das Mittel aus Tag und Nacht."""
    tag = sz["kaelte_temperatur_aussen"] if kaelte else sz["temperatur_aussen"]
    nacht = sz["kaelte_temperatur_aussen_nacht"] if kaelte else sz["temperatur_aussen_nacht"]
    u = uhrzeit(sz, h)
    if u is None:
        return (tag + nacht) / 2
    return tag if sz["tag_von_uhr"] <= u < sz["tag_bis_uhr"] else nacht


def ist_nacht(sz, h):
    u = uhrzeit(sz, h)
    if u is None:
        return False
    von, bis = sz["nacht_von"], sz["nacht_bis"]
    return (u >= von or u < bis) if von > bis else (von <= u < bis)


def oeffnungsfaktor(sz, a, h):
    """0..1 auf die Kapazität: 1 während der Öffnungszeit, sonst `geschlossen_rest`
    (z. B. Notdienst-Apotheke 0,2, Supermarkt 0). Ohne Tagesrhythmus immer 1."""
    u = uhrzeit(sz, h)
    zeiten = sz["oeffnungszeiten"].get(a)
    if u is None or zeiten is None:
        return 1.0
    auf, zu = zeiten
    offen = (auf <= u < zu) if auf < zu else (u >= auf or u < zu)
    return 1.0 if offen else sz["geschlossen_rest"][a]


def warnkapazitaet_faktor(sz, a, h):
    """Aufstockung der Kapazität durch die Stadt (1 = keine). Standard: beginnt mit der
    Warnung (+ Vorlauf). Seit Nachtrag 7 getrennt schaltbar über `aufstockung_ab`:
    "warnung" = mit der Warnung, None = nie, Zahl = ab dieser Stunde (auch ohne Warnung).
    So lassen sich Verhaltens- und Kapazitätseffekt der Warnung einzeln zeigen."""
    start = sz.get("aufstockung_ab", "warnung")
    if start == "warnung":
        start = sz["warnung_ab"]
    if start is None or h < start + sz["warnung_kapazitaet_vorlauf"]:
        return 1.0
    return sz["warnung_kapazitaet"].get(a, 1.0)


def kapazitaet_effektiv(sz, a, h):
    """Kapazität von Service a in Stunde h (Personen pro Stunde, ganzzahlig):
        Kapazität × Stromfaktor × Öffnungsfaktor × Aufstockung nach der Warnung
    Der Lagerbestand kommt in der Schleife dazu (leeres Lager -> 0).
    Mit Tagesrhythmus = None und ohne Warnung ist das wie bis 17.12.2026."""
    if a == "anlaufstelle" and sz.get("anlaufstelle_ab") is not None and h < sz["anlaufstelle_ab"]:
        return 0                  # Leuchtturm noch nicht besetzt (Nachtrag 10)
    faktor = feuerwehr_faktor(sz, h) if a == "anlaufstelle" else 1.0
    return int(round(sz["kapazitaet"][a] * stromfaktor(sz, a, h) * oeffnungsfaktor(sz, a, h)
                     * warnkapazitaet_faktor(sz, a, h) * faktor))


def feuerwehr_faktor(sz, h):
    """Anteil der Leuchtturm-Kräfte, der in Stunde h wirklich am Leuchtturm ist (KRITIS G4).

    Kräfte am Leuchtturm (Soll) = Kapazität / (Kapazität je Kraft · Einwohnerfaktor) × Aufstockung,
    z. B. 13 / 3,25 = 4 Kräfte, nach der Warnung 8. Davon sind feuerwehr_bindung Kräfte im Einsatz
    gebunden, in der Kältewelle (mit winter_kopplungen) zusätzlich feuerwehr_kaelte_bindung.
    Dazu bindet jeder offene Einsatz im Modell feuerwehr_je_einsatz Kräfte (Rückkopplung, seit
    Gegencheck 2b; simuliere setzt sz["_offene_einsaetze"] je Stunde).
    Es bleiben mindestens feuerwehr_mindest_kraefte. Ohne den Schalter: 1,0 (wie V1)."""
    if sz.get("fw_pool"):
        return sz.get("_lt_faktor", 1.0)        # 2d: Ergebnis des Feuerwehr-Pools dieser Stunde
    if not sz["feuerwehr_geteilt"]:
        return 1.0
    soll = (sz["kapazitaet"]["anlaufstelle"] / (sz["kraefte_kapazitaet"] * sz["einwohner_faktor"])
            * warnkapazitaet_faktor(sz, "anlaufstelle", h))
    if soll <= 0:
        return 1.0
    kaelte = sz["kaelte_ab"] is not None and h >= sz["kaelte_ab"]
    gebunden = sz["feuerwehr_bindung"] + (sz["feuerwehr_kaelte_bindung"] if kaelte and sz["winter_kopplungen"] else 0.0)
    # Gegencheck 2b: echte Rückkopplung. Offene Einsätze im Modell (wartende Notrufe + Transporte
    # dieser Stunde, je 2.500 Ew.) binden zusätzlich Kräfte, die dann am Leuchtturm fehlen.
    gebunden += sz["feuerwehr_je_einsatz"] * sz.get("_offene_einsaetze", 0.0)
    da = max(soll - gebunden, min(sz["feuerwehr_mindest_kraefte"], soll))
    return da / soll


def ruhezeit(sz, rng, vorrat_stunden):
    """Ruhestunden nach erfolgreicher Versorgung, abhängig vom Vorrat danach.
    Ohne Mechanik (ruhe_anteil_vorrat = None) fest ruhe_nach_versorgung."""
    vorrat_stunden = np.asarray(vorrat_stunden, float)
    if sz.get("ruhe_anteil_vorrat") is None:
        return np.full(vorrat_stunden.shape, sz["ruhe_nach_versorgung"], int)
    streu = 1 + sz["ruhe_streuung"] * rng.uniform(-1, 1, vorrat_stunden.shape)
    r = sz["ruhe_anteil_vorrat"] * vorrat_stunden * streu
    return np.clip(np.round(r), sz["ruhe_min"], sz["ruhe_max"]).astype(int)


def lager_verbrauch(sz, hort):
    """Lagereinheiten je Bedienung: 1, ein Hortkauf 1 + horten_extra_tage / nachkauf_tage."""
    return np.where(hort, 1 + sz["horten_extra_tage"] / sz["nachkauf_tage"], 1.0)


def lade():
    """Liest die geschätzten Parameter und die (simulierten) Befragten ein."""
    param = json.loads((ORDNER / "daten" / "parameter.json").read_text())
    personen = pd.read_csv(ORDNER / "daten" / "personen_skalen.csv")
    return param, personen


def services_mit_kapazitaet(param):
    """Die Ziele mit Warteschlange und Kapazität (alle außer gebiet_verlassen),
    in der Reihenfolge aus parameter.json."""
    return [a for a in param["aktionen"] if a != ABREISE]


def sigmoid(x):
    """Logistische Funktion: macht aus einem linearen Prädiktor eine Wahrscheinlichkeit."""
    return 1 / (1 + np.exp(-x))


def erzeuge_bevoelkerung(personen, n, param, rng, ziehen=True):
    """Synthetische Bevölkerung: zieht n Befragte mit Zurücklegen.
    (Im echten Projekt würde man auf Zensus-Verteilungen gewichten.)
    ziehen=False: `personen` IST schon die Agententabelle (eine Zeile je Agent, z. B. eine
    synthetische Bevölkerung von Sankt Augustin) und wird 1:1 übernommen."""
    idx = rng.integers(0, len(personen), n) if ziehen else np.arange(n)
    pop = {k: personen[k].to_numpy()[idx].astype(float)
           for k in ["schwere_c", "selbstwirksamkeit_c", "vorrat_tage", "kinder", "auto", "alter_10"]}
    # Merkmale seit 17.12.2026 (PMT/PADM, Förderer/Hindernisse). Fehlen sie in alten
    # Dateien, gelten sie als 0 (= "nein" bzw. Durchschnitt bei zentrierten Skalen).
    for k in PERSON_SPALTEN:
        if k in personen:
            pop[k] = np.nan_to_num(personen[k].to_numpy()[idx].astype(float))
        elif k not in ("wasser_tage", "bargeld_euro", "vorsorge_hausapotheke", "medikamente_vorrat",
                       "kanal_autoradio", "kennt_anlaufstelle"):  # Rückfall in simuliere()
            pop[k] = np.zeros(n)
    pop["u"] = rng.normal(0, param["sd_person"], n)      # individuelle Neigung (Random Intercept)
    return pop


# Personenmerkmale, die das ABM aus personen_skalen.csv übernimmt (seit 17.12.2026)
PERSON_SPALTEN = ["medikamente", "heizung_ohne_strom",
                  "bedrohung", "bewaeltigung", "furcht_c", "vertrauen_behoerden_c", "info_suche_c",
                  # seit Review 2: PADM Beachten, Akteure (Hilfsorg., Medien, Verantwortung),
                  # Handlungskosten (Zielwahl)
                  "beachten_c", "vertrauen_hilfsorg_c", "vertrauen_medien_c",
                  "verantwortung_behoerden_c", "kosten_c",
                  "kanal_app", "kanal_cb", "kanal_radio", "kanal_batterieradio", "kanal_sirene",
                  "kanal_nachbarn", "kanal_social",
                  "info_radio", "info_internet", "info_nachbarn", "info_anlaufstelle", "info_aushang",
                  "mobil_eingeschraenkt", "bus", "pflege", "strom_geraet",
                  # Nachtrag 9: BBK-Vorsorge (Spalten des Methodik-Fragebogens)
                  "wasser_tage", "bargeld_euro", "bbk_index", "stockwerk",
                  # Nachtrag 10: akute Fälle und Medikamente
                  "vorsorge_hausapotheke", "medikamente_vorrat", "vorsorge_powerbank",
                  "kanal_autoradio", "kennt_anlaufstelle"]   # Nachtrag 10c (Methodik-Thread)
# Warnkanäle (Reihenfolge = Code in der Spalte "erster Kanal"); "info" = durch eigene Suche
KANAELE = ["app", "cb", "radio", "batterieradio", "sirene", "social", "nachbarn", "info", "lautsprecher"]
# Gesamtreaktionen, wie sie das ABM unterscheidet (maladaptiv aufgeteilt)
REAKTIONEN_ABM = ["adaptiv", "informieren", "abwarten", "horten", "verdraengen"]


def anteil_nachbarn(sichtbar, n_seite):
    """Anteil der 8 Nachbarzellen (Moore-Nachbarschaft, Torus), die 'sichtbar los' sind."""
    g = sichtbar.reshape(n_seite, n_seite).astype(float)
    summe = sum(np.roll(np.roll(g, dy, 0), dx, 1)
                for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))
    return (summe / 8).ravel()


def szenario_zusammenbauen(szenario=None):
    """Standardwerte mit den Wünschen des Aufrufers überschreiben.
    Die Kapazitäten werden einzeln überschrieben, damit man nur eine ändern kann."""
    # Unbekannte Schlüssel (Tippfehler oder alte Namen wie "hitze_ab", seit 17.12.2026
    # "kaelte_ab") würden sonst stillschweigend ignoriert -> lieber laut abbrechen.
    unbekannt = set(szenario or {}) - set(STANDARD_SZENARIO)
    if unbekannt:
        raise KeyError(f"Unbekannte Szenario-Einstellung(en): {sorted(unbekannt)}. "
                       "Erlaubt sind die Schlüssel von abm.STANDARD_SZENARIO.")
    sz = {**STANDARD_SZENARIO, **(szenario or {})}
    # Verschachtelte Angaben (pro Service) einzeln überschreiben, damit man nur einen
    # Service ändern kann, z. B. {"notstrom_anteil": {"tanken": 0.3}}
    for schluessel in ("kapazitaet", "notstrom_anteil", "rest_ohne_strom", "empfang_pro_stunde",
                       "oeffnungszeiten", "geschlossen_rest", "lager", "nachlieferung_pro_tag",
                       "warnung_kapazitaet"):
        sz[schluessel] = {**STANDARD_SZENARIO[schluessel], **(szenario or {}).get(schluessel, {})}
    return sz


def stundenwahrscheinlichkeit(eta, link):
    """Aus dem linearen Prädiktor die Wahrscheinlichkeit, in DIESER Stunde loszugehen.
    cloglog (seit 17.12.2026, diskretes Hazardmodell): p = 1 − exp(−exp(eta)).
    logit (ältere parameter.json): p = 1 / (1 + exp(−eta))."""
    if link == "cloglog":
        return -np.expm1(-np.exp(np.minimum(eta, 20)))
    return sigmoid(eta)


def simuliere(param, personen, szenario=None, seed=None, zustaende=False, raum=None, agenten=None,
              gruppen_ausgabe=False):
    """Ein Simulationslauf. Gibt eine Tabelle mit einer Zeile pro Stunde zurück.

    Spalten (pro Stunde h):
      anteil_los          – Anteil, der bis h MINDESTENS EINMAL losgegangen ist (wie bisher)
      anteil_versorgt     – Anteil, der bis h mindestens einmal bedient wurde
      anteil_draussen     – Anteil, der in h in einer Schlange steht oder gerade bedient wird
      neu_los             – wie viele in h losgehen (Erst- UND Wiederholungsgänge)
      anteil_ohne_vorrat  – Anteil mit aufgebrauchtem Vorrat (Versorgungslücke; nur Anwesende)
      anteil_gewarnt      – Anteil der Anwesenden, den eine Warnung bis h ERREICHT hat
                            (seit 17.12.2026 = PADM "empfangen", über alle Kanäle)
      anteil_abgereist    – Anteil, der das Gebiet bis h verlassen hat
      abreisen            – wie viele in h abfahren (Verkehrsaufkommen aus der Region heraus)
      nachfrage_gebiet_verlassen – wie viele in h beschließen, das Gebiet zu verlassen
      Für jeden Service a mit Kapazität (einkaufen, tanken, apotheke_arzt, anlaufstelle):
      nachfrage_<a>, schlange_<a>, kritikalitaet_<a>, aufgegeben_<a>, bedient_<a>,
      kapazitaet_eff_<a>  – wie bisher (Kritikalität = Nachfrage / effektive Kapazität;
                            Informationssuchende zählen an der Anlaufstelle mit `info_aufwand`)
      autofahrten_<ziel>, autofahrten – Verkehrsnachfrage (wie bisher)
      servicegrad, versorgungsgrad    – Leistungsmaße für die Resilienzkurve (wie bisher)
    Neu seit 17.12.2026 (PADM/PMT):
      anteil_beachtet, anteil_verstanden – Anteil der Anwesenden, der eine Warnung beachtet
                            bzw. verstanden hat
      empfangen_<kanal>   – Anteil der Anwesenden, den die Warnung ZUERST über diesen Kanal
                            erreicht hat (app, cb, radio, batterieradio, sirene, social,
                            nachbarn, info = eigene Informationssuche); Summe = anteil_gewarnt
      reaktion_<typ>      – wie viele in h eine Gesamtreaktion wählen (adaptiv, informieren,
                            abwarten, horten, verdraengen)
      anteil_infosuche, anteil_horten, anteil_verdraengen – Anteil, der gerade in diesem
                            Zustand ist
      neu_in_schlange     – wie viele sich in h an einem Service neu anstellen
      nachfrage_maladaptiv – davon Hortkäufe (Nachfrage ohne Bedarf)
      info_anlaufstelle   – davon Informationssuchende an der Anlaufstelle
      umwelt              – 1, wenn sichtbare Engpässe als Umweltreiz wirken
    Neu seit 17.12.2026 (Nachtrag 6):
      uhrzeit, nacht      – Uhrzeit (0–23, −1 ohne Tagesrhythmus) und 1 in der Nacht
      abgewiesen_<a>      – wie viele unversorgt heimgehen (Ladenschluss, ausverkauft,
                            Notdienst nur für Dringende)
      lager_<a>           – Restbestand (NaN = unbegrenzt)
      kapazitaet_eff_<a>  – jetzt inkl. Öffnungszeit, Aufstockung und leerem Lager (dann 0)

    Mit zustaende=True gibt es zusätzlich eine Liste mit dem Gitter (Zustandscode je Agent)
    für jede Stunde zurück – für Animationen und räumliche Auswertungen.

    Seit Nachtrag 10 (für die Karte und eine synthetische Bevölkerung), rückwärtskompatibel:
      raum     – None (Gitter n_seite × n_seite, Moore-Nachbarschaft) oder ein dict
                 {"nachbarn": int-Array n × k (Indizes der k Nachbarn je Agent),
                  "mast": int-Array n (Mast/Funkzelle je Agent, 0..M−1)}.
                 Mit raum gibt zustaende=True (df, {"zustand": [Array n je Stunde],
                 "ziel": [Array n je Stunde, Ziel-Index oder −1]}) zurück.
      agenten  – None (Befragte aus `personen` ziehen) oder eine Tabelle mit einer Zeile je
                 Agent (gleiche Spalten wie personen_skalen.csv), die 1:1 übernommen wird.
      Szenario-Schlüssel einwohner_faktor (Standard 1,0) skaliert alle Werte, die "je 2.500 Ew."
      gelten (Kapazitäten, Lager, Nachlieferung, Rettungsdienst, Wärmeplätze), z. B. 2,246 für
      5.615 Agenten.

    Seit Paket V2 (2a):
      gruppen_ausgabe – True: zusätzlich eine Tabelle je Gruppe (Stadt, G1–G4, Mitte; jeweils alle
                 und nur nicht nach BBK Vorsorgende) mit den Maßen Y1–Y5 und der Verteilung der
                 Personenbelastung; Rückgabe dann (df, gruppen_df). Siehe gruppen_kennzahlen().
                 Rechnet nur mit, zieht keine Zufallszahlen: Der Lauf bleibt bitgleich.
    """
    if gruppen_ausgabe and zustaende:
        raise ValueError("gruppen_ausgabe und zustaende bitte nicht gleichzeitig")
    replikat = None
    if BEVOELKERUNG["aktiv"] and raum is None and agenten is None and not zustaende:
        replikat = int(seed or 0) % BEVOELKERUNG["replikate"] + 1
        geladen = bevoelkerung_laden(replikat)
        if gruppen_ausgabe:
            gruppen_laden(replikat)
        if geladen is not None:
            agenten, raum = geladen
            if "einwohner_faktor" not in (szenario or {}):
                szenario = {**(szenario or {}), "einwohner_faktor": len(agenten) / 2500}
    sz = szenario_zusammenbauen(szenario)
    rng = np.random.default_rng(seed)
    f_ew = sz["einwohner_faktor"]
    if f_ew != 1.0:
        sz["kapazitaet"] = {a: v * f_ew for a, v in sz["kapazitaet"].items()}
        sz["lager"] = {a: (None if v is None else v * f_ew) for a, v in sz["lager"].items()}
        sz["nachlieferung_pro_tag"] = {a: v * f_ew for a, v in sz["nachlieferung_pro_tag"].items()}
        sz["rettungsdienst_pro_stunde"] = sz["rettungsdienst_pro_stunde"] * f_ew
        sz["waerme_plaetze"] = int(round(sz["waerme_plaetze"] * f_ew))
    if raum is not None:
        n = len(raum["mast"])
    elif agenten is not None:
        n = len(agenten)
    else:
        n = sz["n_seite"] ** 2
    if agenten is not None:
        if len(agenten) != n:
            raise ValueError(f"agenten hat {len(agenten)} Zeilen, raum aber {n} Agenten")
        pop = erzeuge_bevoelkerung(agenten, n, param, rng, ziehen=False)
        personen = agenten
    else:
        pop = erzeuge_bevoelkerung(personen, n, param, rng)

    def nb_anteil(maske):
        """Anteil der Nachbarn mit maske = True: Gitter (Moore) oder Nachbarliste aus raum."""
        if raum is None:
            return anteil_nachbarn(maske, sz["n_seite"])
        return maske[raum["nachbarn"]].mean(1)
    b = param["handeln"]
    link = param.get("link", "logit")
    aktionen = param["aktionen"]                 # alle 5 Ziele, Index = Position in dieser Liste
    services = services_mit_kapazitaet(param)    # die 4 Ziele mit Schlange
    i_abreise = aktionen.index(ABREISE)
    i_tanken = aktionen.index("tanken")
    i_einkaufen = aktionen.index("einkaufen")
    i_anlauf = aktionen.index("anlaufstelle")
    hat_auto = pop["auto"] == 1
    # Haushalte (seit Nachtrag 11, Hinweis Karten-Thread): Mit einer synthetischen Bevölkerung
    # (Spalte haushalt_id) entscheidet nur die Haushaltsvertretung über das Wegfahren, und alle
    # anwesenden Mitglieder fahren mit. Vorher reiste jede Person einzeln, auch Kinder.
    # Ohne Haushalts-ID (Gitter, Befragte) ist jede Person ihr eigener Haushalt (wie bisher).
    if personen is not None and "haushalt_id" in personen and ("haushaltsvertretung" in personen
                                                                or "rolle" in personen):
        hh = pd.factorize(personen["haushalt_id"].to_numpy())[0]
        # Vertretung = Bezugsperson (rolle 1 im Lebensformenkonzept des Mikrozensus)
        darf_abreisen = (personen["haushaltsvertretung"].to_numpy() == 1 if "haushaltsvertretung" in personen
                         else personen["rolle"].to_numpy() == 1)
    else:
        hh = None
        darf_abreisen = np.ones(n, bool)

    # --- Szenario-Hebel auf die Bevölkerung anwenden (Kampagne, Vertrauen) ---
    pop["bewaeltigung"] = pop["bewaeltigung"] + sz["kampagne_bewaeltigung"]
    pop["vorrat_tage"] = pop["vorrat_tage"] + sz["kampagne_vorrat_tage"]
    # Wasser- und Bargeld-Vorsorge (Nachtrag 9). Fehlen die Spalten (alte Dateien), werden
    # sie aus Annahmen gezogen: Wasser = Teil des Lebensmittelvorrats, Bargeld mit bargeld_anteil.
    if "wasser_tage" not in personen:
        pop["wasser_tage"] = pop["vorrat_tage"] * rng.uniform(0.1, 0.9, n)
    if "bargeld_euro" in personen:
        pop["hat_bargeld"] = (pop["bargeld_euro"] >= sz["einkauf_euro"]).astype(float)
    else:
        pop["hat_bargeld"] = (rng.random(n) < sz["bargeld_anteil"]).astype(float)
    pop["wasser_tage"] = pop["wasser_tage"] + sz["kampagne_vorrat_tage"]
    # Nachtrag 10: Hausapotheke und Medikamentenvorrat (Tage) aus dem Survey; fehlen sie
    # (alte Dateien), zieht das ABM sie aus Annahmen (70 % Hausapotheke, Vorrat Gamma(2; 4)).
    if "vorsorge_hausapotheke" not in personen:
        pop["vorsorge_hausapotheke"] = (rng.random(n) < 0.7).astype(float)
    if "medikamente_vorrat" not in personen:
        pop["medikamente_vorrat"] = np.where(pop["medikamente"] == 1, rng.gamma(2, 4, n), 0.0)
    # --- Batterieradio auf den Regler-Anteil bringen (Nachtrag 11): wer eins hat, behält es,
    #     solange der Anteil sinken muss, verlieren es zufällig Ausgewählte (und umgekehrt) ---
    if sz["batterieradio_anteil"] is not None:
        hat_r = pop["kanal_batterieradio"] == 1
        ziel_r, ist_r = sz["batterieradio_anteil"], hat_r.mean()
        u_r = rng.random(n)
        if ziel_r < ist_r:
            pop["kanal_batterieradio"] = (hat_r & (u_r < ziel_r / max(ist_r, 1e-9))).astype(float)
        else:
            pop["kanal_batterieradio"] = (hat_r | (u_r < (ziel_r - ist_r) / max(1 - ist_r, 1e-9))).astype(float)
    # --- BBK-Vorsorge als Anteil der Haushalte (Nachtrag 11) ---
    # "Vorgesorgt" heißt: ≥ 10 Tage Lebensmittel UND Wasser UND Batterieradio (BBK-Ratgeber).
    # Status quo = Anteil, der das laut (simulierten) Daten schon erfüllt. Ist der Regler höher,
    # werden zufällig weitere Haushalte ergänzt (alle Mitglieder gemeinsam, wenn es Haushalte
    # gibt); unter den Status quo wird niemand "entsorgt".
    bbk_ziel = 1.0 if sz["bbk_vorsorge"] else sz["bbk_anteil"]       # D1 (bbk_vorsorge) = alle
    ist_bbk = ((pop["vorrat_tage"] >= sz["bbk_vorrat_tage"]) & (pop["wasser_tage"] >= sz["bbk_vorrat_tage"])
               & (pop["kanal_batterieradio"] == 1))
    bbk_status_quo = float(ist_bbk.mean())
    bbk = np.zeros(n, bool)
    if bbk_ziel is not None:
        p_zus = 1.0 if bbk_ziel >= 1 else max(0.0, (bbk_ziel - bbk_status_quo) / max(1 - bbk_status_quo, 1e-9))
        u = rng.random(hh.max() + 1)[hh] if hh is not None else rng.random(n)
        bbk = ist_bbk | (u < p_zus)
    # Modul B: Standard aus → bbk_v (Vorräte) und bbk_i (Information) sind dasselbe wie bbk
    modul_b = sz["modul_b_alpha"] is not None
    bbk_v = bbk_i = bbk
    b_var = np.zeros(n, bool)                   # Vorsorgende unter den NICHT festgehaltenen Haushalten
    modulb_info = {}
    if modul_b:
        bbk, bbk_v, bbk_i, b_var, mb_fest, modulb_info = modul_b_zuteilen(
            sz, agenten, replikat, hh, ist_bbk, bbk, seed)
        vorrat_vor_bbk = pop["vorrat_tage"].copy()       # für den Hilfe-Knockout (Schatten-Vorrat)
        wasser_vor_bbk = pop["wasser_tage"].copy()
    if bbk.any():
        pop["vorsorge_hausapotheke"] = np.where(bbk_v, 1.0, pop["vorsorge_hausapotheke"])
        pop["medikamente_vorrat"] = np.where(bbk_v & (pop["medikamente"] == 1),
                                             np.maximum(pop["medikamente_vorrat"], sz["bbk_vorrat_tage"]),
                                             pop["medikamente_vorrat"])
        # 10 Tage Lebensmittel und Wasser, Batterieradio, Bargeld
        pop["vorrat_tage"] = np.where(bbk_v, np.maximum(pop["vorrat_tage"], sz["bbk_vorrat_tage"]), pop["vorrat_tage"])
        pop["wasser_tage"] = np.where(bbk_v, np.maximum(pop["wasser_tage"], sz["bbk_vorrat_tage"]), pop["wasser_tage"])
        pop["kanal_batterieradio"] = np.where(bbk_i, 1.0, pop["kanal_batterieradio"])
        pop["hat_bargeld"] = np.where(bbk_i, 1.0, pop["hat_bargeld"]) if "hat_bargeld" in pop else bbk_i.astype(float)
    pop["vertrauen_behoerden_c"] = np.clip(pop["vertrauen_behoerden_c"] + sz["vertrauen_verschiebung"], -2, 2)
    # Mehr Vertrauen -> Warnungen werden eher beachtet (geschätzte latente Steigung aus 02)
    pop["beachten_c"] = pop["beachten_c"] + param.get("padm", {}).get("beachten_steigung", 0.0) * sz["vertrauen_verschiebung"]

    # --- PADM: individuelle Wahrscheinlichkeiten, eine Warnung zu beachten / zu verstehen ---
    padm = param.get("padm", {})
    def p_aus(teil):
        if teil not in padm:
            return np.ones(n)          # alte parameter.json: jede Warnung wirkt
        k = padm[teil]
        return sigmoid(k["Intercept"] + k["vertrauen_behoerden_c"] * pop["vertrauen_behoerden_c"])
    p_beachten, p_verstehen = p_aus("beachten"), p_aus("verstehen")
    # Review 2 (K1): Beachten und Verstehen sind PERSONENEIGENSCHAFTEN ("Wie sehr nehme ich
    # Warnungen ernst?"), keine Chance pro Kontakt. Darum EINMAL je Agent würfeln.
    # Verstehen setzt Beachten voraus (PADM-Kette). Eine Sirene allein sagt nicht, was zu
    # tun ist: Nur ein Teil (sirene_verstehen_faktor) versteht sie ohne weiteren Text.
    beachtet_person = rng.random(n) < p_beachten
    versteht_person = beachtet_person & (rng.random(n) < p_verstehen)
    versteht_sirene = rng.random(n) < sz["sirene_verstehen_faktor"]

    # Personenteil des linearen Prädiktors: alle Koeffizienten, deren Name eine
    # Personen-Spalte ist (bedrohung, bewaeltigung, kinder, pflege …). Die Situation
    # (Dauer, Nachbarn, Warnung, Umweltreiz, Vorrat) kommt jede Stunde dazu.
    # Seit Review 2 (K3): vorrat_tage ist der Vorrat ZU BEGINN (konstant, wie in Survey und
    # Spiel) und gehört darum zum Personenteil. Das Schrumpfen der Vorräte steckt in
    # log_stunde; ein leerer Vorrat wirkt nur über die Notfallregel.
    SITUATIV = {"Intercept", "log_stunde", "nachbarn", "warnung", "umwelt",
                "warnkanal_app", "warnkanal_sirene", "warnkanal_nachbar", "warnung_x_beachten",
                "reaktion_informieren", "reaktion_abwarten", "reaktion_horten",
                "reaktion_verdraengen", "slot_2", "slot_3"}

    def personenteil(bedrohung):
        x = dict(pop, bedrohung=bedrohung,
                 bedrohung_x_bewaeltigung=bedrohung * pop["bewaeltigung"])
        teil = b["Intercept"] + pop["u"]
        for k, v in b.items():
            if k not in SITUATIV:
                teil = teil + v * x[k]
        if sz["absicht_korrektur"]:
            teil = teil + param["game_verschiebung"]
        return teil

    # Welche Wirkung hat eine beachtete Warnung je Kanal? Textwarnungen (App, Cell
    # Broadcast, Radio, soziale Medien, Aushang/Info) wirken wie "app" in der Vignette,
    # die Sirene wie "sirene", Mundpropaganda wie "nachbar".
    def kanalwirkung(kanal):
        typ = {"sirene": "warnkanal_sirene", "nachbarn": "warnkanal_nachbar"}.get(kanal, "warnkanal_app")
        return b.get(typ, b.get("warnung", 0.0))

    # Review 2 (K2): Der Kanal-Koeffizient stammt aus Vignetten, in denen alle die Warnung
    # gelesen haben. Wie stark jemand darauf reagiert, hängt geschätzt von beachten_c ab
    # (warnung × beachten). Darum filtert das ABM NUR nach Empfang und zinst nicht noch
    # einmal mit P(beachten) ab.
    warn_beachten = b.get("warnung_x_beachten", 0.0) * pop["beachten_c"]

    # --- Zustände der Agenten ---
    vorrat = pop["vorrat_tage"] * 24          # Vorrat in STUNDEN (aus der Befragung), sinkt;
                                              # das Hazardmodell nutzt den Startwert pop["vorrat_tage"]
    wartet = np.zeros(n, bool)                # steht gerade in einer Schlange
    wartezeit = np.zeros(n, int)              # seit wie vielen Stunden in der Schlange
    ziel = np.full(n, -1)                     # Index (in `aktionen`) des Ziels
    will_weg = np.zeros(n, bool)              # tankt gerade, um danach abzureisen
    weg = np.zeros(n, bool)                   # hat das Gebiet verlassen (fällt aus der Nachfrage)
    je_los = np.zeros(n, bool)                # mindestens einmal losgegangen
    je_versorgt = np.zeros(n, bool)           # mindestens einmal bedient
    zuletzt_draussen = np.full(n, -10_000)    # Stunde, in der man zuletzt draußen war
    ruhe_bis = np.zeros(n, int)               # vor dieser Stunde geht man nicht erneut los
    # PADM-Zustände
    empfangen = np.zeros(n, bool)             # Warnung erreicht
    erster_kanal = np.full(n, -1)             # über welchen Kanal zuerst (Index in KANAELE)
    beachtet = np.zeros(n, bool)
    verstanden = np.zeros(n, bool)
    warn_wirkung = np.zeros(n)                # Wirkung der empfangenen Warnung auf eta (Kanal)
    info_bis = np.zeros(n, int)               # Informationssuche bis (ausschließlich) zu dieser Stunde
    info_quelle = np.full(n, "", dtype=object)
    # Gesamtreaktion als ZUSTAND (Review 2, K4): Index in REAKTIONEN_ABM, -1 = noch keine
    reaktion = np.full(n, -1)
    # Innentemperatur (Nachtrag 8)
    tau = rng.uniform(sz["tau_min"], sz["tau_max"], n)
    t_innen = np.full(n, float(sz["temperatur_start"]))
    t_halten = np.where(pop["heizung_ohne_strom"] == 1, sz["heizung_ohne_strom_temperatur"], -np.inf)
    unter_warm = np.zeros(n, bool)            # schon einmal unter warm_schwelle (für Neubewertung)
    unter_kalt = np.zeros(n, bool)
    # Mobilfunk (Nachtrag 9): Jeder Mast deckt ein Quadrat von mast_block × mast_block Zellen.
    # Jeder Mast bekommt eine Zufallszahl; er läuft, solange sie unter dem Anteil der
    # Netzkurve liegt. So fallen ganze Gebiete aus, und ein toter Mast bleibt tot.
    if raum is None:
        zeile, spalte = np.divmod(np.arange(n), sz["n_seite"])
        bloecke = -(-sz["n_seite"] // sz["mast_block"])
        mast = (zeile // sz["mast_block"]) * bloecke + spalte // sz["mast_block"]
        mast_u = rng.random(bloecke * bloecke)
    else:
        mast = np.asarray(raum["mast"], int)       # Funkzelle je Agent (Karte)
        # Paket V2: Die Zahl der Masten kommt aus raum (mast_xy), damit auch Masten ohne
        # zugeordnete Agenten mitzählen. Ohne mast_xy wie V1 (größter Index + 1).
        mast_anzahl = len(raum["mast_xy"]) if "mast_xy" in raum else mast.max() + 1
        mast_u = rng.random(mast_anzahl)
    # Redundanz (Schalter mast_redundanz): k Standorte je Mast. Ein Zug je Mast bleibt, nur die
    # Schwelle steigt auf 1 − (1 − p)^k. So bleibt „ein toter Mast bleibt tot“ erhalten, und es
    # werden keine zusätzlichen Zufallszahlen gezogen.
    mast_gewicht = (np.asarray(raum["mast_gewicht"], float)
                    if sz["mast_redundanz"] and raum is not None and "mast_gewicht" in raum else None)

    def masten_an(p_netz):
        """Je Mast: läuft er in dieser Stunde? (Länge = Zahl der Masten)"""
        if mast_gewicht is None:
            return mast_u < p_netz
        return mast_u < 1 - (1 - p_netz) ** mast_gewicht
    akku = rng.uniform(sz["akku_start_min"], sz["akku_start_max"], n)
    # Sirene: wer im Hörbereich einer funktionierenden Sirene wohnt (Annahme)
    hoert_sirene = rng.random(n) < sz["sirene_reichweite"]
    # Leitungswasser: wer es wann verliert (dauerhaft); höhere Stockwerke zuerst, sonst zufällig
    # Mit Stockwerk-Angabe (MA12) verlieren Wohnungen ab wasser_stockwerk_ab (seit Nachtrag 10:
    # 6. Stock, vorher 4.) zuerst den Druck.
    wasser_score = rng.random(n) + (1.0 * (pop["stockwerk"] >= sz["wasser_stockwerk_ab"])
                                    if "stockwerk" in personen else 0.0)
    wasser_u = (np.argsort(np.argsort(wasser_score)) + 0.5) / n   # Rang -> gleichverteilt 0–1
    wasser = pop["wasser_tage"] * 24          # Wasservorrat in Stunden (nur ohne Leitungswasser genutzt)
    kein_geld = np.zeros(n, bool)             # schon einmal ohne Geld abgewiesen
    luecke_dauer = np.zeros(n, int)           # Stunden am Stück ohne Essen oder Wasser
    # Nachtrag 10: akuter Fall offen (krank/verletzt, nicht zu Hause lösbar); Medikamente in Stunden
    akut = np.zeros(n, bool)
    med_stunden = pop["medikamente_vorrat"] * 24
    # Wer kennt die KAT-Leuchttürme? Wer sie als Infoquelle angibt (Survey) – alle anderen
    # erst, wenn sie gewarnt wurden (Warntexte nennen die Anlaufstellen).
    # Seit Nachtrag 10c eigene Survey-Frage AS01 (kennt_anlaufstelle); alte Dateien: info_anlaufstelle
    if "kennt_anlaufstelle" not in pop:
        pop["kennt_anlaufstelle"] = pop["info_anlaufstelle"].copy()
    kennt_anlauf = pop["kennt_anlaufstelle"] == 1
    if "kanal_autoradio" not in pop:
        pop["kanal_autoradio"] = pop["auto"].copy()      # alte Dateien: jedes Auto hat ein Radio
    hat_autoradio = pop["kanal_autoradio"] == 1
    # Kettenprüfung: Notruf, Rettungsdienst, Wärmestube, Gerät, Bargeld, Umweltreiz je Person
    akut_schwer = np.zeros(n, bool)          # B4: offener Akutfall braucht Rettungsdienst
    notruf = np.zeros(n, bool)               # B4: Notruf abgesetzt, wartet auf den Rettungsdienst
    rd_guthaben = 0.0                        # B4: angesammelte Einsatzkapazität (Bruchteile)
    waerme_bis = np.zeros(n, int)            # B5: in der Wärmestube bis (ausschließlich) Stunde
    geraet_rest = np.full(n, float(sz["geraet_akku_stunden"]))   # B10: Geräteakku in Stunden
    bargeld = (pop["bargeld_euro"].astype(float) if "bargeld_euro" in personen
               else pop["hat_bargeld"] * 100.0)                  # B9: Bargeld in Euro (Zustand)
    bargeld = np.where(bbk_i, np.maximum(bargeld, 200.0), bargeld)  # BBK: Bargeld für einige Tage
    umwelt_kennt = np.zeros(n, bool)         # B13: weiß, dass Läden zu sind
    je_anlauf = np.zeros(n, bool)            # war schon einmal (bedient) an der Anlaufstelle
    # Powerbank (BBK-Liste, Survey vorsorge_powerbank): eine volle Ladung als Reserve
    powerbank = (pop["vorsorge_powerbank"] if "vorsorge_powerbank" in pop else np.zeros(n)).astype(float)
    powerbank = np.where(bbk_i, 1.0, powerbank)
    if modul_b:
        # Wege-Knockouts (5b.5): Schatten-Vorrat ohne Vorsorge (Hilfe), Sperre der Radio-Weitergabe (Information)
        mb_aus = set(sz["modul_b_wege_aus"])
        vorrat_sch = vorrat_vor_bbk * 24.0
        wasser_sch = wasser_vor_bbk * 24.0
    je_luecke_lang = np.zeros(n, bool)        # schon einmal ≥ versorgung_luecke_stunden am Stück
    je_verdraengt = np.zeros(n, bool)
    hort_gang = np.zeros(n, bool)             # aktueller Gang ist ein Hortkauf
    info_gang = np.zeros(n, bool)             # aktueller Gang ist Informationssuche (Anlaufstelle)
    umwelt = 0                                # sichtbare Engpässe in der Vorstunde?
    umwelt_seit = None
    # Lagerbestände (Einheiten = Bedienungen); unbegrenzt = inf
    lager = {a: (np.inf if sz["lager"].get(a) is None else float(sz["lager"][a])) for a in services}
    modulb_phantom = {}                       # Modul B: bediente Phantomnachfrage je Service
    eingeschraenkt_vor = {a: False for a in services}   # Vorstunde: Strom fehlt oder ausverkauft
    ausverkauft_vor = {a: False for a in services}
    stau_vor = {a: False for a in services}             # Vorstunde: K > 1 (für Gewarnte sichtbar)

    verlauf = {"stunde": [], "anteil_los": [], "anteil_versorgt": [], "anteil_draussen": [],
               "neu_los": [], "anteil_ohne_vorrat": [], "anteil_gewarnt": [],
               "anteil_abgereist": [], "abreisen": [], f"nachfrage_{ABREISE}": [],
               "autofahrten": [], "servicegrad": [], "versorgungsgrad": [], "schutzgrad": [], "anteil_kalt": [], "wartende_ueberlastet": [], "bbk_anteil_status_quo": [], "bbk_anteil_ist": [],
               "anteil_beachtet": [], "anteil_verstanden": [], "anteil_infosuche": [],
               "anteil_horten": [], "anteil_verdraengen": [], "neu_in_schlange": [],
               "nachfrage_maladaptiv": [], "info_anlaufstelle": [], "umwelt": [],
               "anteil_abwarten": [], "nachbarn_mittel": [],
               "temperatur_innen_mittel": [], "anteil_unter_16": [], "anteil_unter_12": [],
               "temperatur_aussen": [],
               "anteil_netz": [], "anteil_akku_leer": [], "anteil_ohne_leitungswasser": [],
               "anteil_ohne_wasser": [], "kauf_ohne_geld": [],
               "anteil_luecke_lang": [], "je_luecke_lang": [],
               "je_anlaufstelle": [], "akut_neu": [], "akut_offen": [], "medikament_leer": [], "kennt_anlaufstelle": [],
               "notruf_wartet": [], "rettungsdienst_einsaetze": [], "waermestube_belegt": [],
               "waermestube_abgewiesen": [], "kritikalitaet_waermestube": [], "bargeld_mittel": [],
               "uhrzeit": [], "nacht": []}
    for k in KANAELE:
        verlauf[f"empfangen_{k}"] = []
    for r in REAKTIONEN_ABM:
        verlauf[f"reaktion_{r}"] = []
    for a in services:
        for spalte in ("nachfrage", "schlange", "kritikalitaet", "aufgegeben", "bedient",
                       "kapazitaet_eff", "abgewiesen", "lager"):
            verlauf[f"{spalte}_{a}"] = []
    for a in aktionen:
        verlauf[f"autofahrten_{a}"] = []
    gitter = []
    ziele = []                                # nur mit raum: Ziel je Agent und Stunde
    masten = []                               # nur mit raum: Netz je Funkzelle und Stunde

    def neu_empfangen(wer, kanal, zuordnen=True):
        """PADM Schritt 2+3: Warnung kommt bei `wer` über `kanal` an; beachten/verstehen würfeln.
        Gibt zurück, wer die Warnung erstmals erhalten hat (für den Reaktions-Auslöser).
        zuordnen=False: den "ersten Kanal" setzt der Aufrufer (mehrere Kanäle in derselben Stunde)."""
        nonlocal empfangen
        erst = wer & ~empfangen
        # B12: Wo die Leuchttürme sind, sagen nur Text- und Sprachkanäle, nicht der Sirenenton
        if kanal != "sirene":
            kennt_anlauf[wer] = True
        if zuordnen:
            erster_kanal[erst] = KANAELE.index(kanal)
        empfangen |= wer
        # Beachten/Verstehen: Personeneigenschaft (einmal gewürfelt), hier nur abgelesen
        beachtet[wer & beachtet_person] = True
        klar = versteht_person if kanal != "sirene" else (versteht_person & versteht_sirene)
        verstanden[wer & klar] = True
        # Wirkung auf die Rate: die (größte) Wirkung der Kanäle, über die man gewarnt wurde
        w = kanalwirkung(kanal)
        warn_wirkung[wer] = np.maximum(warn_wirkung[wer], w)
        return erst

    # --- Paket 2b: KRITIS Gesundheit. Eigener Zufallsstrom (rng_v2), damit der V1-Strom unberührt bleibt
    kritis = sz["kritis_gesundheit"]
    heime = sz["kritis_heime"]
    rd_dauer = None
    im_heim = np.zeros(n, bool)
    if heime and "pflegeart" in personen:
        im_heim = personen["pflegeart"].to_numpy() == 4
        # G2 Pflegeheim: Das Heim versorgt aus seinem Lager (Vorrat, Wasser, Medikamente für
        # heim_vorrat_tage), das Haus kühlt langsamer aus (ohne Notstrom fällt die Heizung trotzdem aus)
        heim_h = sz["heim_vorrat_tage"] * 24
        vorrat = np.where(im_heim, np.maximum(vorrat, heim_h), vorrat)
        wasser = np.where(im_heim, np.maximum(wasser, heim_h), wasser)
        med_stunden = np.where(im_heim, np.maximum(med_stunden, heim_h), med_stunden)
        tau = np.where(im_heim, tau * sz["heim_tau_faktor"], tau)
    if kritis:
        rng_v2 = np.random.default_rng([int(seed or 0), 2026])
        # G1: RTW-Stunden je Einsatz = (2 × Fahrzeit + Übergabe) / 60
        if agenten is not None and "km_id" in agenten:
            rd_dauer = (2 * klinik_fahrzeit(agenten, sz) + sz["rd_uebergabe_min"]) / 60.0
        else:
            rd_dauer = np.full(n, sz["rd_referenz_dauer"])
        # G5 Dialyse: wer, und wann ist die nächste Sitzung fällig (gleichverteilt im Intervall)
        dialyse = rng_v2.random(n) < sz["dialyse_anteil"]
        dialyse_faellig = rng_v2.uniform(0, sz["dialyse_intervall"], n)
        dialyse_verpasst = 0
    # --- Paket 2b: soziales Netz (eigener Zufallsstrom rng_n; V1-Strom bleibt, wo möglich, ausgerichtet)
    mit_netz = sz["netz_v2"]
    if mit_netz:
        if raum is None or "netz" not in raum:
            raise ValueError("netz_v2 braucht die Bevölkerung mit Netz: bevoelkerung_aktivieren(netz=True)")
        nm = netz_vorbereiten(raum["netz"], agenten)
        rng_n = np.random.default_rng([int(seed or 0), 2027])
        hh_n = nm["hh"]
        hilfe_budget = np.full(nm["H"], sz["hilfe_budget_h"] * sz["hilfe_budget_faktor"])
        hilfe_dringend = np.zeros(nm["H"], bool)    # von Nachsehen/Pflegedienst gemeldet
        alter_p = agenten["alter"].to_numpy() if "alter" in agenten else np.zeros(n)
        allein = nm["groesse"][hh_n] == 1
        nachsehen_ziel = allein & (alter_p >= sz["nachsehen_alter"]) & ~im_heim
        nachsehen_wieder = np.zeros(n)          # frühestens dann der nächste Besuch
        # Pflegedienst: ein Dienst je Klient (Spalte von P), Besuch fällig
        p_csr = nm["P"]
        hat_dienst_hh = np.asarray(p_csr.sum(1)).ravel() > 0
        dienst_hh = np.where(hat_dienst_hh, np.asarray(p_csr.argmax(1)).ravel(), -1)
        pfl_amb = (agenten["pflegeart"].to_numpy() == 2) if "pflegeart" in agenten else np.zeros(n, bool)
        klient = pfl_amb & (dienst_hh[hh_n] >= 0)
        klient_dienst = dienst_hh[hh_n]
        n_dienste = p_csr.shape[1]
        klienten_je_dienst = np.bincount(klient_dienst[klient], minlength=n_dienste)
        besuch_faellig = rng_n.uniform(0, sz["pflegedienst_besuch_h"], n)
        if sz["pflege_v3"]:
            # 2d (4.4/4.5): Triage-Klassen, letzter Besuch, verpasst je Klient
            pfl_klasse = np.where(pop["strom_geraet"] == 1, 0, np.where(nm["groesse"][hh_n] == 1, 1, 2))
            letzter_besuch = besuch_faellig - sz["pflegedienst_besuch_h"]
            pfl_verpasst = np.zeros(n, bool)
            pfl_ohne_kontakt = np.zeros(n, bool)
            kraefte_dienst = klienten_je_dienst * (1 + sz["pflege_reserve"]) / sz["pflege_besuche_je_kraft_tag"]
            pflege_v3_zaehler = {"pflege_klienten_verpasst": 0, "pflege_ohne_kontakt_24h": 0,
                                 "pflege_waermestube": 0, "pflege_medikamente": 0}
        netz_zaehler = {"hilfe": 0, "nachsehen": 0, "nachsehen_notruf": 0, "pflege_besuche": 0,
                        "pflege_verpasst": 0, "geruechte": 0, "warnung_netz": 0}
        if sz["pflege_v3"]:
            netz_zaehler.update(pflege_v3_zaehler)
            del netz_zaehler["pflege_verpasst"]          # R5: alter Zähler gilt nur ohne pflege_v3
    # --- Paket 2d: Einsatzkräfte (eigener Zufallsstrom rng_d) ---
    einsatz = sz["einsatz_arten"]
    pool_rd = sz["rd_pool"] and kritis
    pool_fw = sz["fw_pool"]
    if einsatz or pool_rd or pool_fw:
        rng_d = np.random.default_rng([int(seed or 0), 2029])
        rd1 = np.zeros(n, bool)                       # Vorrangklasse RD1 (Gerät, lebensbedrohlich)
        geraet_gemeldet = np.zeros(n, bool)
        geraet_lebenswichtig = (pop["strom_geraet"] == 1) & (rng_d.random(n) < sz["geraet_lebenserhaltend_anteil"])
        # Nachprüfung R1: Akkulaufzeit je Gerät streuen statt überall genau geraet_akku_stunden
        # (sonst sind alle Akkus in derselben Stunde leer). Ein Anteil hat Ersatzakku/O2-Flasche.
        geraet_kap = rng_d.uniform(sz["geraet_akku_min_h"], sz["geraet_akku_max_h"], n)
        geraet_kap = geraet_kap * np.where(rng_d.random(n) < sz["geraet_ersatz_anteil"], 2.0, 1.0)
        if einsatz:
            geraet_rest = np.where(pop["strom_geraet"] == 1, geraet_kap, geraet_rest)
        # Nachprüfung R3: Heime aus kritis.json (Pflegeheime ohne Notstrom); Bewohner gleichmäßig
        # zufällig auf die Heime verteilt (Annahme, keine Platzzahlen)
        heime_ohne_ns = [o for o in kritis_laden()["orte"]
                         if o.get("typ") == "pflegeheim" and str(o.get("notstrom", "")).startswith("nein")]
        n_heime = len(heime_ohne_ns) if im_heim.any() else 0
        # Abschlussprüfung: Bewohner nach den Platzzahlen aus kritis.json verteilen (167/106/261/49)
        gew = np.array([float(o.get("bewohner") or 1) for o in heime_ohne_ns] or [1.0])
        heim_nr = np.where(im_heim, rng_d.choice(len(gew), n, p=gew / gew.sum()), -1)
        aggregat_seit = np.full(max(n_heime, 1), -1)      # Stunde, seit der das Aggregat läuft (−1 = keins)
        aggregat_kaputt = np.zeros(max(n_heime, 1), bool)
        heim_versorgt = np.zeros(n, bool)
        notruf_seit = np.full(n, -1.0)                # Stunde, seit der der Notruf wartet
        skala = n / 56060.0                            # Fahrzeuge sind für ganz Sankt Augustin angegeben
        rtw_frei_ab = None
        transport_seit = []                            # Warteschlange der Krankentransporte (Entstehungsstunde)
        kz_2d = {"rd_einsaetze": 0, "rd_wartestunden": 0.0, "rd_ueber_1h": 0, "rd1_einsaetze": 0,
                 "geraet_notfaelle": 0, "fw_brand": 0.0, "fw_lt_faktor_min": 1.0, "fw_heime_versorgt": 0,
                 "fw_heim_stunden": 0, "rd_transporte": 0, "rd_transporte_offen": 0}
    # --- Paket 2c: Tank und Festnetz (eigener Zufallsstrom, nur wenn eingeschaltet) ---
    if sz["tank_modul"] or sz["festnetz_usv_anteil"] > 0:
        rng_c = np.random.default_rng([int(seed or 0), 2028])
        # je Haushalt gleich (ein Auto, ein Anschluss): Zufallszahl je Haushalt, dann auf Personen
        hh_c = hh if hh is not None else np.arange(n)
        u_hh = rng_c.random(int(hh_c.max()) + 1)
        tank_genug = u_hh[hh_c] < sz["tank_genug_anteil"]
        festnetz = rng_c.random(int(hh_c.max()) + 1)[hh_c] < sz["festnetz_usv_anteil"]
    # --- Paket 2b: Winter-Kopplungen (Zustände; ziehen keine Zufallszahlen) ---
    winter = sz["winter_kopplungen"]
    if winter:
        pflegebedarf = (personen["pflegebedarf"].to_numpy() == 1 if "pflegebedarf" in personen
                        else np.zeros(n, bool))           # V1-Dateien haben kein pflegebedarf
        leitung_gefroren = np.zeros(n, bool)
        frost_summe = 0.0
        grad_vorher = np.zeros(n)                       # Kältegrad der Vorstunde (für den Akku)
    # --- Paket V2: Ausgabe je Gruppe (nur Buchführung, keine Zufallszahlen) ---
    if gruppen_ausgabe:
        g_namen, g_matrix = gruppen_matrix(agenten, n, bbk, replikat)
        if sz["platzhalter_gruppen"] and ("G1", "alle") in g_namen:
            # Präreg 7.5 Platzhalter-Test: Pseudogruppen „pseudo_01“ … in der Größe von G1, ohne
            # Zurücklegen gezogen aus G1 ∪ Mitte. Eigener Zufallsstrom (Seed, 2030), damit alle
            # übrigen Ergebnisse bitgleich bleiben. Wenn das Modell Gruppenunterschiede nur über
            # begründete Mechanismen erzeugt, liegen echte Gruppen außerhalb der Pseudo-Verteilung,
            # Pseudogruppen dagegen zwischen G1 und Mitte.
            rng_p = np.random.default_rng([int(seed or 0), 2030])
            m_g1 = g_matrix[:, g_namen.index(("G1", "alle"))].astype(bool)
            m_mi = g_matrix[:, g_namen.index(("mitte", "alle"))].astype(bool)
            pool_p = np.flatnonzero(m_g1 | m_mi)
            spalten_p = []
            for j_p in range(int(sz["platzhalter_gruppen"])):
                m_p = np.zeros(n, bool)
                m_p[rng_p.choice(pool_p, int(m_g1.sum()), replace=False)] = True
                g_namen.append((f"pseudo_{j_p + 1:02d}", "alle"))
                spalten_p.append(m_p)
            g_matrix = np.column_stack([g_matrix] + spalten_p).astype(np.int32)
        g_offen, g_unges, g_da = [], [], []        # je Stunde: Summe je Gruppe
        mangel_summe = np.zeros(n, np.int32)       # Y2: Summe der gleichzeitigen Mängel über Stunden
        mangel_serie = np.zeros(n, np.int32)       # Stunden am Stück mit ≥ 2 Mängeln
        y1 = np.zeros(n, bool)                     # Y1: schon einmal ≥ 12 h am Stück mit ≥ 2 Mängeln
        y1_o = np.zeros(n, bool)                   # dito ohne Info-Mangel (Sensitivität, 2c)
        serie_o = np.zeros(n, np.int32)
        kalt_stunden = np.zeros(n, np.int32)       # Stunden mit Kälte-Mangel (2c)
        schwer_stunden = np.zeros(n, np.int32)     # Stunden mit offenem SCHWEREM Notfall (2d, Y5c)
        akut_stunden = np.zeros(n, np.int32)       # Y5b: Stunden mit offenem Akutfall
    for h in range(1, sz["stunden"] + 1):
        kaelte = sz["kaelte_ab"] is not None and h >= sz["kaelte_ab"]
        # Netz je Agent: Mast am Wohnort läuft UND Handy-Akku nicht leer
        p_netz = 0.0 if (sz["netzausfall_ab"] is not None and h >= sz["netzausfall_ab"]) \
            else stufe(sz["netz_kurve"], h)
        if winter and kaelte:
            p_netz *= sz["kaelte_mast_faktor"]      # S: Batterien der Mast-USV halten bei Frost kürzer
        mast_an = masten_an(p_netz)[mast]
        # Kettenprüfung B6: Das Auto lädt das Handy nur bei Fahrten (siehe Bedienung), nicht dauerhaft
        verbrauch = np.where(mast_an, sz["akku_verbrauch"], sz["akku_verbrauch_ohne_netz"])
        if winter:   # S: Lithium-Akkus verlieren in kalten Räumen Kapazität (Kältegrad der Vorstunde)
            verbrauch = verbrauch * (1 + (sz["kaelte_akku_faktor"] - 1) * np.minimum(grad_vorher, 1))
        akku = np.maximum(akku - verbrauch, 0)
        nachladen = (akku <= 0) & (powerbank > 0)          # Powerbank anstecken
        akku[nachladen] = powerbank[nachladen]; powerbank[nachladen] = 0.0
        hat_netz = mast_an & (akku > 0)
        netz_weg = ~hat_netz                      # je Agent (früher ein Schalter für alle)
        # Leitungswasser je Haushalt
        hat_wasser = wasser_u < stufe(sz["wasser_kurve"], h)
        if winter:
            hat_wasser &= ~leitung_gefroren         # S: eingefrorene Leitung bleibt zu
        nacht = ist_nacht(sz, h)
        oeffnung = {a: oeffnungsfaktor(sz, a, h) for a in services}
        # Nachtrag 9: Ein Service, der wegen des Ausfalls gar keine Kapazität mehr hat (kein
        # Notstrom, kein Rest, z. B. Tankstellen nach Diesel-Ende), ist dunkel und erkennbar zu.
        # Wie bei der Nachtschließung geht dann niemand hin (sonst entstünden "Schlangen" vor
        # geschlossenen Türen). Das ist ein Ausfall, kein Kippen durch Überlast.
        strom_zu = {a: round(sz["kapazitaet"][a] * stromfaktor(sz, a, h)) == 0 for a in services}
        if "anlaufstelle" in services and sz.get("anlaufstelle_ab") is not None and h < sz["anlaufstelle_ab"]:
            strom_zu["anlaufstelle"] = True       # noch nicht besetzt: niemand geht hin
        da = ~weg
        # Nachlieferung einmal am Tag (6 Uhr bzw. alle 24 h ohne Tagesrhythmus)
        if h > 1 and (uhrzeit(sz, h) == 6 if uhrzeit(sz, h) is not None else (h - 1) % 24 == 0):
            for a in services:
                lager[a] += sz["nachlieferung_pro_tag"].get(a, 0)

        # 0a) Auskühlen: Innentemperatur nähert sich der Außentemperatur (Kältewelle: kälter)
        t_aussen = aussentemperatur(sz, h, kaelte)
        if pool_fw:
            t_h = np.where(heim_versorgt, np.maximum(t_halten, sz["warm_schwelle"] + 2.0), t_halten)
            t_innen = np.maximum(t_aussen + (t_innen - t_aussen) * np.exp(-1.0 / tau), np.minimum(t_h, t_innen))
        else:
            t_innen = np.maximum(t_aussen + (t_innen - t_aussen) * np.exp(-1.0 / tau), np.minimum(t_halten, t_innen))
        grad = np.clip((sz["warm_schwelle"] - t_innen) / (sz["warm_schwelle"] - sz["kalt_schwelle"]), 0, 2)
        grad = np.where(h < waerme_bis, 0.0, grad)   # B5: in der Wärmestube ist es warm
        grad_kalt = np.clip((sz["kalt_schwelle"] - t_innen) / (sz["warm_schwelle"] - sz["kalt_schwelle"]), 0, 1)
        neu_kalt = (da & (t_innen < sz["warm_schwelle"]) & ~unter_warm) | (da & (t_innen < sz["kalt_schwelle"]) & ~unter_kalt)
        unter_warm |= t_innen < sz["warm_schwelle"]
        unter_kalt |= t_innen < sz["kalt_schwelle"]
        if winter:
            grad_vorher = grad
            # S: Leitung friert in einer ausgekühlten Wohnung ein (dauerhaft bis Stundenende 72)
            if sz["leitung_frost_modus"] == "frostsumme":
                # 2c: Leitungen in Außenwänden/Kellern frieren erst, wenn es draußen lange genug
                # gefroren hat (Kelvin-Stunden unter 0 °C) UND die Wohnung ausgekühlt ist
                frost_summe += max(0.0, -t_aussen)
                if frost_summe >= sz["leitung_frost_gradstunden"]:
                    leitung_gefroren |= t_innen < sz["leitung_frost_temperatur"]
            else:
                leitung_gefroren |= t_innen < sz["leitung_frost_temperatur"]
        # 0b) Verbrauchen: Vorrat sinkt um eine Stunde (in kalter Wohnung schneller), nicht unter 0
        vorrat = np.maximum(vorrat - (1.0 + (sz["kaelte_verbrauch"] - 1.0) * np.minimum(grad, 1)), 0)
        wasser = np.where(hat_wasser, wasser, np.maximum(wasser - 1.0, 0))   # Wasservorrat nur ohne Leitung
        if modul_b:
            vorrat_sch = np.maximum(vorrat_sch - (1.0 + (sz["kaelte_verbrauch"] - 1.0) * np.minimum(grad, 1)), 0)
            wasser_sch = np.where(hat_wasser, wasser_sch, np.maximum(wasser_sch - 1.0, 0))
        ohne_wasser = ~hat_wasser & (wasser <= 0)                            # weder Leitung noch Vorrat
        if mit_netz and not ist_nacht(sz, h):
            # Paket 2b, überarbeitet nach dem Gegencheck: Nachbarschaftshilfe MIT Massenerhaltung.
            # - Bedürftig: Haushalt, in dem jemand ohne Essen oder ohne Wasser ist.
            # - Ereignis je BEDÜRFTIGEM Haushalt (nicht je Kontakt): Wahrscheinlichkeit hilfe_rate_tag
            #   je Tag, auf hilfe_stunden_tag Tagstunden verteilt, × Helfergewicht (höchstens 1).
            #   Dringend (gemeldet durch Nachsehen/Pflegedienst): in dieser Stunde sicher, wenn ein Helfer da ist.
            # - Helfer: Kontakte in Haus/Nachbarschaft/Familie (gewichtet), die selbst mehr als
            #   hilfe_schwelle_tage Essen bzw. Wasser (oder Leitungswasser) und Restbudget haben.
            # - Genau EIN Helfer je Hilfe (zufällig, nach Gewicht); was er gibt, fehlt ihm danach.
            nz_essen = da & (vorrat <= 0) & ~im_heim
            nz_wasser = da & ohne_wasser & ~im_heim
            if (nz_essen | nz_wasser).any():
                H = nm["H"]
                schwelle = sz["hilfe_schwelle_tage"] * 24
                nz_bed = _hh_maske(nm, nz_essen | nz_wasser)
                hh_leitung = _hh_maske(nm, da & hat_wasser)
                if modul_b and "hilfe" in mb_aus:
                    # Modul B, Hilfe-Weg aus: Vorsorgende helfen nur mit dem, was sie OHNE Vorsorge hätten
                    v_k = np.where(b_var, np.minimum(vorrat, vorrat_sch), vorrat)
                    w_k = np.where(b_var, np.minimum(wasser, wasser_sch), wasser)
                else:
                    v_k, w_k = vorrat, wasser
                nz_kann = (_hh_maske(nm, da & (v_k > schwelle))
                           & (hh_leitung | _hh_maske(nm, da & (w_k > schwelle)))
                           & (hilfe_budget > 0))
                nz_k = nm["hilfe"] @ nz_kann.astype(float)
                p_std = 1 - (1 - sz["hilfe_rate_tag"]) ** (1.0 / sz["hilfe_stunden_tag"])
                nz_p = np.where(hilfe_dringend, 1.0, p_std * np.minimum(nz_k, 1.0))
                nz_geholfen = nz_bed & (nz_k > 0) & (rng_n.random(H) < nz_p)
                hilfe_dringend[:] = False
                if nz_geholfen.any():
                    zeilen = np.flatnonzero(nz_geholfen)
                    # einen Helfer je Haushalt ziehen: Kantengewicht × Zufallszahl, Maximum je Zeile
                    m = nm["hilfe"][zeilen].multiply(nz_kann[None, :].astype(float)).tocsr()
                    m.data = m.data * rng_n.random(len(m.data))
                    helfer = np.asarray(m.argmax(axis=1)).ravel()
                    # Bedarf in Personenstunden (Essen und Wasser getrennt)
                    bedarf_e = np.bincount(hh_n, weights=nz_essen * sz["hilfe_menge_h"], minlength=H)[zeilen]
                    bedarf_w = np.bincount(hh_n, weights=nz_wasser * sz["hilfe_menge_h"], minlength=H)[zeilen]
                    # Budget bindet je Helfer (mehrere Bedürftige können denselben Helfer ziehen)
                    nachfrage = np.bincount(helfer, weights=bedarf_e + bedarf_w, minlength=H)
                    quote = np.divide(hilfe_budget, nachfrage, out=np.ones(H), where=nachfrage > 0)
                    quote = np.minimum(quote, 1.0)[helfer]
                    gabe_e, gabe_w = bedarf_e * quote, bedarf_w * quote
                    # Empfänger: gleichmäßig auf die bedürftigen Personen des Haushalts
                    n_e = np.bincount(hh_n, weights=nz_essen, minlength=H)
                    n_w = np.bincount(hh_n, weights=nz_wasser, minlength=H)
                    an_e = np.zeros(H); an_e[zeilen] = gabe_e
                    an_w = np.zeros(H); an_w[zeilen] = gabe_w
                    vorrat = vorrat + nz_essen * np.divide(an_e, n_e, out=np.zeros(H), where=n_e > 0)[hh_n]
                    wasser = wasser + nz_wasser * np.divide(an_w, n_w, out=np.zeros(H), where=n_w > 0)[hh_n]
                    # Geber: Essen immer vom Vorrat; Wasser nur dann vom Vorrat, wenn keine Leitung läuft
                    ab_e = np.bincount(helfer, weights=gabe_e, minlength=H)
                    ab_w = np.bincount(helfer, weights=gabe_w, minlength=H) * ~hh_leitung
                    hilfe_budget = np.maximum(hilfe_budget - ab_e - np.bincount(helfer, weights=gabe_w, minlength=H), 0)
                    vorrat = np.maximum(vorrat - (ab_e / nm["groesse"])[hh_n], 0)
                    wasser = np.maximum(wasser - (ab_w / nm["groesse"])[hh_n], 0)
                    netz_zaehler["hilfe"] += len(zeilen)
                    ohne_wasser = ~hat_wasser & (wasser <= 0)

        # 1) Hinweisreize
        #    a) Nachbarn. Standard (seit Review 2, wie die Vignette): kumulativer Anteil der
        #       Nachbarn, die seit Beginn schon losgegangen oder abgereist sind, gekappt bei
        #       nachbarn_max. Alt ("sichtbar"): wer in den letzten sichtbar_stunden draußen war.
        if mit_netz and sz["nachbarn_modus"] == "kumulativ":
            # Paket 2b: Anteil der Kontakte (Haus, Nachbarn, Familie, Bekannte), aus deren Haushalt
            # jemand losgegangen/abgereist ist. Komplexe Ansteckung: nz_erst ab ≥ 2 solchen Kontakten.
            nz_x_h = _hh_maske(nm, je_los | weg)
            nz_nb_h = _netz_anteil(nm["sozial"], nz_x_h)
            if sz["komplexe_ansteckung"]:
                nz_nb_h = np.where(nm["sozial01"] @ nz_x_h.astype(float) >= sz["ansteckung_min_kontakte"], nz_nb_h, 0.0)
            nb = np.minimum(nz_nb_h[hh_n], sz["nachbarn_max"])
        elif sz["nachbarn_modus"] == "kumulativ":
            nb = np.minimum(nb_anteil(je_los | weg), sz["nachbarn_max"])
        else:
            sichtbar = (h - zuletzt_draussen) <= sz["sichtbar_stunden"]
            nb = nb_anteil(sichtbar)
        #    b) Umweltreiz wie in der Vignette: Supermarkt oder Tankstelle wegen des Ausfalls
        #       geschlossen bzw. stark eingeschränkt (Strom-Kapazität unter der Schwelle) oder
        #       ausverkauft (Vorstunde). Nachtschließung und Schlangen zählen nicht.
        umwelt = int(any(stromfaktor(sz, a, h) < sz["umwelt_kapazitaet_schwelle"] or ausverkauft_vor[a]
                         for a in sz["umwelt_services"] if a in services))
        # Kettenprüfung B13: Den Umweltreiz kennt nur, wer selbst unterwegs war, wessen Nachbarn
        # losgegangen sind (die erzählen es) oder wer eine Warnung/Info bekommen hat. Vorher war
        # er ab Stunde 1 für alle an – eine Information ohne Kanal.
        if umwelt:
            umwelt_kennt_vor = umwelt_kennt.copy()
            umwelt_kennt |= da & (je_los | (nb > 0) | empfangen)
            umwelt_neu_ind = umwelt_kennt & ~umwelt_kennt_vor
        else:
            umwelt_neu_ind = np.zeros(n, bool)
        umwelt_ind = umwelt * umwelt_kennt
        umwelt_neu = False                    # Auslöser jetzt je Person (umwelt_neu_ind)

        # 2) Empfang über die Kanäle (nur Anwesende; Mobilfunkkanäle nur mit Netz)
        warnung_aktiv = sz["warnung_ab"] is not None and h >= sz["warnung_ab"]
        erst_gewarnt = np.zeros(n, bool)
        if warnung_aktiv:
            ep = sz["empfang_pro_stunde"]
            vorher = empfangen.copy()
            treffer = {}                  # wer erreicht die Warnung in dieser Stunde über welchen Kanal
            for kanal in sz["warnkanaele"]:
                hat = pop[f"kanal_{kanal}"] == 1
                if kanal in ("app", "cb", "social"):
                    hat = hat & hat_netz                      # nur mit Netz und Akku
                if kanal == "radio":
                    # Netzradio geht nicht, Autoradio schon – aber nur, wer gerade im Auto sitzt:
                    # in der Vorstunde unterwegs oder bewusst ins Auto gesetzt (Kettenprüfung B6)
                    im_auto = (zuletzt_draussen >= h - 1) | (rng.random(n) < sz["autoradio_rate"])
                    hat = hat_auto & im_auto & hat_autoradio   # Autoradio (WK01_08, Nachtrag 10c)
                if kanal == "sirene" and h != sz["warnung_ab"]:
                    continue                                  # Sirene nur in der Warnstunde
                if kanal == "sirene":
                    hat = hat & hoert_sirene                  # nur im Hörbereich
                wer = hat & da & (rng.random(n) < ep[kanal])
                treffer[kanal] = wer
                erst_gewarnt |= neu_empfangen(wer, kanal, zuordnen=False)
            # "Zuerst über Kanal X": Wer in derselben Stunde über mehrere Kanäle gewarnt wird,
            # bekommt einen davon zufällig zugeordnet (fair, unabhängig von der Reihenfolge)
            if treffer:
                namen = list(treffer)
                los = np.vstack([treffer[k] * rng.random(n) for k in namen])   # 0, wo kein Treffer
                erst = erst_gewarnt & ~vorher
                erster_kanal[erst] = [KANAELE.index(namen[j]) for j in los[:, erst].argmax(0)]
            # Mundpropaganda: wer Nachbarn hat, die informieren würden, erfährt es mit
            # Wahrscheinlichkeit p × Anteil der Nachbarn, die es schon wissen
            if mit_netz:
                # Paket 2b: Warnung über das Netz. (1) im selben Haus sofort, (2) persönlich bei
                # Nachbarn, Familie und Bekannten bis 1 km (Kanal Nachbarn, Rate wie V1),
                # (3) Familie/Bekannte weiter weg per Telefon (beide brauchen Netz), (4) digitale
                # Gruppe (Netz + Akku). Der V1-Zufallswert wird für (2) weiterverwendet.
                nz_u = rng.random(n)
                nz_sender = empfangen & da
                if modul_b and "information" in mb_aus:
                    # Modul B, Info-Weg aus: wer als Vorsorgender zuerst übers Batterieradio gewarnt
                    # wurde, gibt die Warnung nicht weiter
                    nz_sender = nz_sender & ~(b_var & (erster_kanal == KANAELE.index("batterieradio")))
                nz_x_h = _hh_maske(nm, nz_sender)
                nz_x_netz = _hh_maske(nm, nz_sender & hat_netz)
                nz_offen = da & ~empfangen
                nz_w_haus = nz_offen & (rng_n.random(n) < sz["netz_haus_rate"]
                                        * np.minimum(nm["haus"] @ nz_x_h.astype(float), 1.0)[hh_n])
                nz_w_pers = (nz_offen & (pop["kanal_nachbarn"] == 1)
                          & (nz_u < ep["nachbarn"] * _netz_anteil(nm["persoenlich"], nz_x_h)[hh_n]))
                nz_w_tel = (nz_offen & hat_netz
                         & (rng_n.random(n) < sz["netz_telefon_rate"] * _netz_anteil(nm["fern"], nz_x_netz)[hh_n]))
                nz_in_gruppe = (nm["D"] @ ((nm["D"].T @ nz_x_netz.astype(float)) > 0).astype(float)) > 0
                nz_w_grp = nz_offen & hat_netz & nz_in_gruppe[hh_n] & (rng_n.random(n) < sz["netz_gruppe_rate"])
                nz_wer = nz_w_haus | nz_w_pers | nz_w_tel | nz_w_grp
                nz_erst = neu_empfangen(nz_wer, "nachbarn")
                erst_gewarnt |= nz_erst
                netz_zaehler["warnung_netz"] += int(nz_erst.sum())
                if sz["geruechte_anteil"] > 0:
                    # Gerüchte (nur Sensitivität): ein Teil der Netz-Warnungen ist nz_falsch – man hält
                    # sich für informiert, kennt aber den Leuchtturm nicht und hat nichts verstanden.
                    nz_falsch = nz_erst & (rng_n.random(n) < sz["geruechte_anteil"])
                    verstanden[nz_falsch] = False
                    kennt_anlauf[nz_falsch] = False
                    netz_zaehler["geruechte"] += int(nz_falsch.sum())
            else:
                nb_gewarnt = nb_anteil(empfangen & da)
                wer = ((pop["kanal_nachbarn"] == 1) & da & ~empfangen
                       & (rng.random(n) < ep["nachbarn"] * nb_gewarnt))
                erst_gewarnt |= neu_empfangen(wer, "nachbarn")
            # Lautsprecherwagen und Aushänge (Nachtrag 10): erreichen jeden, der zu Hause ist,
            # ohne Gerät, aber nur langsam (Fahrzeuge kommen nicht überall hin) und nur tags.
            # Berlin 2026: Hauptweg, erreichte aber nur einen Teil.
            u_jetzt = uhrzeit(sz, h)
            tags = u_jetzt is None or sz["tag_von_uhr"] <= u_jetzt < sz["tag_bis_uhr"]
            if (sz.get("lautsprecher_empfang") and h >= sz["warnung_ab"] + sz["lautsprecher_vorlauf"]
                    and (tags or not sz["lautsprecher_nur_tags"])):
                wer = da & ~empfangen & (rng.random(n) < sz["lautsprecher_empfang"])
                erst_gewarnt |= neu_empfangen(wer, "lautsprecher")

        # Ende einer Informationssuche: hat die gewählte Quelle etwas gebracht?
        fertig = da & (info_bis == h) & ~info_gang
        if warnung_aktiv and fertig.any():
            hilft = np.zeros(n, bool)
            q = info_quelle
            hilft |= (q == "radio") & ((pop["kanal_batterieradio"] == 1) | hat_auto)
            hilft |= (q == "internet") & hat_netz
            if mit_netz:
                nz_x_h = _hh_maske(nm, empfangen & da).astype(float)
                hilft |= (q == "nachbarn") & (((nm["persoenlich"] + nm["haus"]) @ nz_x_h) > 0)[hh_n]
            else:
                hilft |= (q == "nachbarn") & (nb_anteil(empfangen & da) > 0)
            hilft |= (q == "aushang")
            erst_gewarnt |= neu_empfangen(fertig & hilft, "info")

        # 3) Bewertung (PMT): Bedrohung aus der Befragung; Kälte erhöht sie
        bedrohung = pop["bedrohung"] + sz["kaelte_schwere"] * np.minimum(grad, 1)
        kaelte_neu = sz["kaelte_ab"] is not None and h == sz["kaelte_ab"]

        # 4) Gesamtreaktion (PMT + PADM) als ZUSTAND, seit Review 2 (K4):
        #    Jeder Agent bewertet die Lage zu Beginn (h = 1) und dann NUR, wenn sich die Lage
        #    für ihn ändert (Neubewertung): erste Warnung erhalten, Umweltreiz erstmals da,
        #    Kältewelle beginnt, eigene Informationssuche beendet. Die Wahl ersetzt die alte
        #    Reaktion. Die Hinweisreize (Warnung, Umweltreiz, Nachbarn) gehen wie in der
        #    Vignette in das Reaktionsmodell ein – so ist die Bewertung dynamisch, ohne die
        #    Bedrohung doppelt zu erhöhen. Zu jedem Zeitpunkt entspricht der Anteil einer
        #    Reaktion damit dem, was die Befragten für DIESE Lage angeben.
        info_ende = da & (info_bis == h) & ~info_gang
        # Neubewertung auch, wenn die eigene Wohnung erstmals unter 16 bzw. 12 °C fällt
        ausloeser = erst_gewarnt | info_ende | neu_kalt | umwelt_neu_ind
        if h == 1 or umwelt_neu or kaelte_neu:
            ausloeser[:] = True
        ausloeser &= da & ~((h < info_bis) | info_gang)      # mitten in der Infosuche: später
        anzahl = {r: 0 for r in REAKTIONEN_ABM}
        if "reaktion" in param and ausloeser.any():
            idx = np.flatnonzero(ausloeser)
            x = {"Intercept": np.ones(len(idx)), "bedrohung": bedrohung[idx],
                 "bewaeltigung": pop["bewaeltigung"][idx],
                 "bedrohung_x_bewaeltigung": bedrohung[idx] * pop["bewaeltigung"][idx],
                 "warnung": empfangen[idx].astype(float),
                 "umwelt": umwelt_ind[idx].astype(float),
                 "nachbarn": nb[idx] * sz["sozial_faktor"]}
            nutzen = [np.zeros(len(idx))]                       # adaptiv = Referenz
            for r in ("informieren", "abwarten", "maladaptiv"):
                u_r = np.zeros(len(idx))
                for k, v in param["reaktion"][r].items():
                    u_r = u_r + v * (x[k] if k in x else pop[k][idx])
                if r == "informieren":
                    # beachtet, aber nicht verstanden -> man will erst wissen, was zu tun ist (ANNAHME)
                    unklar = (empfangen & beachtet & ~verstanden)[idx]
                    u_r = u_r + sz["unklar_info_bonus"] * unklar
                nutzen.append(u_r)
            nutzen = np.vstack(nutzen).T
            w = np.exp(nutzen - nutzen.max(1, keepdims=True))
            w /= w.sum(1, keepdims=True)
            wahl = (rng.random((len(idx), 1)) > w.cumsum(1)).sum(1)   # 0 adaptiv … 3 maladaptiv
            horten = rng.random(len(idx)) < param["reaktion_detail"]["horten"]
            typ = np.array(["adaptiv", "informieren", "abwarten", "maladaptiv"])[wahl]
            typ = np.where(typ == "maladaptiv", np.where(horten, "horten", "verdraengen"), typ)
            vorher_info = reaktion[idx] == REAKTIONEN_ABM.index("informieren")
            reaktion[idx] = [REAKTIONEN_ABM.index(t) for t in typ]
            for r in REAKTIONEN_ABM:
                anzahl[r] = int((typ == r).sum())
            # Wer (neu) "informieren" wählt, sucht info_dauer Stunden lang (ANNAHME zur Dauer).
            # Nach einer gerade beendeten Suche beginnt keine neue (sonst Endlosschleife).
            i_info = idx[(typ == "informieren") & ~(info_ende[idx] & vorher_info)]
            info_bis[i_info] = h + sz["info_dauer"]
            for j in i_info:     # Quelle: zufällig unter den Quellen, die die Person nennt
                quellen = [q for q in ("radio", "internet", "nachbarn", "anlaufstelle", "aushang")
                           if pop[f"info_{q}"][j] == 1]
                if pop["mobil_eingeschraenkt"][j] == 1:
                    quellen = [q for q in quellen if q not in ("anlaufstelle", "aushang")]
                if not warnung_aktiv:
                    # vor der offiziellen Warnung gibt es an der Anlaufstelle noch nichts zu erfahren
                    quellen = [q for q in quellen if q != "anlaufstelle"]
                info_quelle[j] = rng.choice(quellen) if quellen else "nachbarn"
            je_verdraengt[idx[typ == "verdraengen"]] = True
        for r in REAKTIONEN_ABM:
            verlauf[f"reaktion_{r}"].append(anzahl[r])
        ist = {r: reaktion == REAKTIONEN_ABM.index(r) for r in REAKTIONEN_ABM}

        # 5) Entscheiden: Rate pro Stunde aus dem Hazardmodell. Seit Review 2:
        #    Vorrat zu Beginn (vorrat_start, im Personenteil), Warnung nach Empfang mit
        #    Kanal- und Beachten-Wirkung, Gesamtreaktion mit geschätzten Koeffizienten.
        reakt_teil = sum(b.get(f"reaktion_{r}", 0.0) * ist[r] for r in REAKTIONEN_ABM if r != "adaptiv")
        eta = (personenteil(bedrohung) + b["log_stunde"] * np.log(h)
               + b["nachbarn"] * sz["sozial_faktor"] * nb
               + b.get("umwelt", 0.0) * umwelt_ind
               + (warn_wirkung + warn_beachten) * empfangen
               + reakt_teil)
        p = stundenwahrscheinlichkeit(eta, link)
        # Ruhephase nach Versorgung / Aufgeben (außer der Vorrat ist aufgebraucht)
        # Versorgungslücke (Nachtrag 9): Lebensmittel aufgebraucht ODER kein Wasser mehr
        luecke = (vorrat <= 0) | ohne_wasser
        # Nachtrag 10: akute Ereignisse. Rate je Stunde aus der Tagesrate; Kinder doppelt.
        rate = sz["akut_rate_pro_tag"] / 24 * np.where(pop["kinder"] == 1, sz["akut_kinder_faktor"], 1.0)
        if winter:   # S: Kälte macht Stürze, CO, Infekte häufiger; Pflegebedürftige viel häufiger
            g1 = np.minimum(grad, 1)
            rate = rate * (1 + (sz["kaelte_akut_faktor"] - 1) * g1) \
                * np.where(pflegebedarf, 1 + (sz["pflege_kaelte_akut_faktor"] - 1) * g1, 1.0)
        ereignis = da & ~akut & (rng.random(n) < rate)
        zu_hause = ereignis & (pop["vorsorge_hausapotheke"] == 1) & (rng.random(n) < sz["akut_hausapotheke_loest"])
        neu_akut = ereignis & ~zu_hause
        akut |= neu_akut
        schwer_v1 = neu_akut & (rng.random(n) < sz["akut_schwer_anteil"])   # V1-Ziehung bleibt (Zufallsstrom)
        if einsatz:
            # 2d (4.2): schwere Notfälle aus der Grundrate des Rettungsdienstes × Ausfallfaktor, in der
            # Kälte (mit S) und bei Pflegebedarf erhöht wie die Akutrate; die Akutrate liefert nur noch
            # leichte Fälle (Arzt, Apotheke, Hausapotheke).
            p_n = sz["notfall_je_1000_jahr"] / 1000 / 8760 * sz["notfall_ausfall_faktor"]
            if winter and kaelte:
                g1_ = np.minimum(grad, 1)
                p_n = p_n * (1 + (sz["kaelte_akut_faktor"] - 1) * g1_) * np.where(
                    pflegebedarf, 1 + (sz["pflege_kaelte_akut_faktor"] - 1) * g1_, 1.0)
            neu_schwer = da & ~akut_schwer & (rng_d.random(n) < p_n)
            if sz["geraet_einsatz"]:
                g_neu = da & geraet_lebenswichtig & (geraet_rest <= 0) & ~geraet_gemeldet & ~akut_schwer
                geraet_gemeldet |= g_neu
                rd1 |= g_neu
                neu_schwer |= g_neu
                kz_2d["geraet_notfaelle"] += int(g_neu.sum())
            akut |= neu_schwer
            akut_schwer |= neu_schwer
        else:
            akut_schwer |= schwer_v1
        # B4: Schwerer Fall mit Netz -> 112 von zu Hause (geht laut Annahme über jedes Netz,
        # das am Wohnort läuft; Akku nötig). Ohne Netz muss jemand zum Leuchtturm.
        notruf |= akut_schwer & hat_netz & da
        if sz["festnetz_usv_anteil"] > 0:
            notruf |= akut_schwer & festnetz & da       # 2c: Festnetz mit Batterie/USV
        if mit_netz and not nacht:
            # Paket 2b: Nachsehen bei Älteren, die allein leben. Kontakte in Haus, Nachbarschaft
            # und Familie, die selbst da sind und vom Ausfall wissen, schauen vorbei (Tagesrate je
            # älterem Haushalt, nachsehen_rate_tag). Wirkung: Notruf für einen schweren Akutfall (zu Fuß zum Leuchtturm
            # oder per Telefon) und Hilfe mit Vorrat, wenn nötig.
            nz_ziel = nachsehen_ziel & da & (h >= nachsehen_wieder)
            if nz_ziel.any():
                nz_kann_h = _hh_maske(nm, da & empfangen & ~nachsehen_ziel)
                nz_k = (nm["hilfe"] @ nz_kann_h.astype(float))[hh_n]
                # je Haushalt normiert (wie die Hilfe): Tagesrate auf hilfe_stunden_tag verteilt × Gewicht ≤ 1
                nz_p = (1 - (1 - sz["nachsehen_rate_tag"]) ** (1.0 / sz["hilfe_stunden_tag"])) * np.minimum(nz_k, 1.0)
                nz_besucht = nz_ziel & (rng_n.random(n) < nz_p)
                nachsehen_wieder = np.where(nz_besucht, h + sz["nachsehen_abstand_h"], nachsehen_wieder)
                nz_neu_not = nz_besucht & akut_schwer & ~notruf
                notruf |= nz_neu_not
                # Gegencheck 2b: kein Vorrat aus dem Nichts. Der Besuch meldet den Bedarf; geholfen
                # wird in der nächsten Tagstunde über die Nachbarschaftshilfe (mit Budget und Geber).
                hilfe_dringend |= _hh_maske(nm, nz_besucht & ((vorrat <= 0) | ohne_wasser))
                netz_zaehler["nachsehen"] += int(nz_besucht.sum())
                netz_zaehler["nachsehen_notruf"] += int(nz_neu_not.sum())
            # Pflegedienst (bipartit P): Klienten (pflegeart 2) brauchen alle 24 h einen Besuch.
            # Kapazität je Dienst und Tagstunde = Klienten / 12; nach pflegedienst_sprit_h nur noch
            # der Anteil pflegedienst_rest (kein Nachtanken). Besuch: Medikamente, Essen, Notruf.
            nz_faellig = klient & da & (h >= besuch_faellig)
            if nz_faellig.any():
                if sz["pflege_v3"]:
                    # 2d: Kapazität aus Personal. Verfügbar = (1 − betroffen) × Kinderbetreuung × Erschöpfung;
                    # Gatter Sprit (eigener Tank bis pflegedienst_sprit_h, danach nur mit offener
                    # Tankstelle) und Mobilfunk (ohne Netz keine Umplanung); Besuche dauern länger.
                    verf = ((1 - sz["pflege_betroffen"])
                            * (1 - sz["pflege_kinder"] if h >= sz["pflege_kinder_ab_h"] else 1.0)
                            * (sz["pflege_erschoepfung"] if h >= sz["pflege_erschoepfung_ab_h"] else 1.0))
                    tank_offen_p = (not strom_zu["tanken"]) and lager["tanken"] >= 1
                    if h >= sz["pflegedienst_sprit_h"] and not tank_offen_p:
                        verf *= sz["pflegedienst_rest"]
                    kl = klient & da
                    netz_k = float(hat_netz[kl].mean()) if kl.any() else 1.0
                    verf *= sz["pflege_ohne_netz"] + (1 - sz["pflege_ohne_netz"]) * netz_k
                    g_k = float(grad[kl].mean()) if kl.any() else 0.0
                    mehr = (1 + sz["pflege_mehraufwand"] + sz["pflege_mehraufwand_kaelte"] * g_k) * (
                        0.7 + 0.3 * sz["fahrzeit_faktor_ausfall"])                 # ~30 % der Zeit ist Fahrt
                    je_stunde = kraefte_dienst * verf * sz["pflege_besuche_je_kraft_tag"] / 15.0 / mehr
                    nz_kap = np.floor(je_stunde + rng_n.random(n_dienste)).astype(int)
                    nz_idx = np.flatnonzero(nz_faellig)
                    # Triage: je Dienst P1 (Gerät) vor P2 (allein) vor P3, darin die am längsten Fälligen
                    nz_idx = nz_idx[np.lexsort((rng_n.random(len(nz_idx)), besuch_faellig[nz_idx],
                                                pfl_klasse[nz_idx], klient_dienst[nz_idx]))]
                else:
                    nz_fakt = 1.0 if h < sz["pflegedienst_sprit_h"] else sz["pflegedienst_rest"]
                    nz_kap = np.floor(klienten_je_dienst / 12.0 * nz_fakt + rng_n.random(n_dienste)).astype(int)
                    nz_idx = np.flatnonzero(nz_faellig)
                    nz_idx = nz_idx[np.lexsort((rng_n.random(len(nz_idx)), klient_dienst[nz_idx]))]
                nz_d_idx = klient_dienst[nz_idx]
                nz_start = np.searchsorted(nz_d_idx, nz_d_idx, side="left")
                nz_rang = np.arange(len(nz_idx)) - nz_start
                nz_ok = nz_idx[nz_rang < nz_kap[nz_d_idx]]
                nz_besucht = np.zeros(n, bool)
                nz_besucht[nz_ok] = True
                if sz["pflege_v3"]:
                    # verpasst je Klient: Verspätung über 6 h (P1) bzw. 12 h (P2/P3) seit Fälligkeit
                    grenze = np.where(pfl_klasse == 0, sz["pflege_spaet_p1_h"], sz["pflege_spaet_p23_h"])
                    pfl_verpasst |= nz_faellig & ~nz_besucht & (h - besuch_faellig > grenze)
                    letzter_besuch = np.where(nz_besucht, float(h), letzter_besuch)
                    intervall = np.where(pfl_klasse == 2, sz["pflege_p3_intervall_h"], sz["pflegedienst_besuch_h"])
                    besuch_faellig = np.where(nz_besucht, h + intervall, besuch_faellig)
                    # Folgen eines Besuchs (4.6): Dauermedikation aus dem Dienst, Geräte-Akku über die
                    # Feuerwehr getauscht, Ausgekühlte in die Wärmestube (soweit Plätze frei)
                    med_neu = nz_besucht & (pop["medikamente"] == 1) & (med_stunden < 24)
                    med_stunden = np.where(med_neu, 24.0, med_stunden)
                    geraet_rest = np.where(nz_besucht & (pop["strom_geraet"] == 1),
                                           np.maximum(geraet_rest, geraet_kap if einsatz else sz["geraet_akku_stunden"]),
                                           geraet_rest)
                    kalt_k = np.flatnonzero(nz_besucht & (grad >= 1) & (waerme_bis <= h))
                    platz = max(int(round(sz["waerme_plaetze"] * feuerwehr_faktor(sz, h)))
                                - int(((h < waerme_bis) & ~weg).sum()), 0)
                    rein_k = kalt_k[:platz]
                    waerme_bis[rein_k] = h + 1 + sz["waerme_dauer_max"]
                    netz_zaehler["pflege_waermestube"] += len(rein_k)
                    netz_zaehler["pflege_medikamente"] += int(med_neu.sum())
                else:
                    besuch_faellig = np.where(nz_besucht, h + sz["pflegedienst_besuch_h"], besuch_faellig)
                # Gegencheck 2b: Der Dienst bringt keine Vorräte (kein Lager im Modell). Er setzt den
                # Notruf ab und meldet Bedarf an Essen/Wasser an die Nachbarschaftshilfe.
                notruf |= nz_besucht & akut_schwer
                hilfe_dringend |= _hh_maske(nm, nz_besucht & ((vorrat <= 0) | ohne_wasser))
                netz_zaehler["pflege_besuche"] += len(nz_ok)
                if not sz["pflege_v3"]:   # R5: alter Zähler (je Stunde, ab 24 h) nur ohne pflege_v3
                    netz_zaehler["pflege_verpasst"] += int((nz_faellig & ~nz_besucht & (h >= besuch_faellig + 24)).sum())
            if sz["pflege_v3"]:
                # R5: P3 wird planmäßig nur alle 48 h besucht und zählt hier nicht mit
                pfl_ohne_kontakt |= klient & da & (pfl_klasse < 2) & (h - letzter_besuch > 24)
                netz_zaehler["pflege_klienten_verpasst"] = int(pfl_verpasst.sum())
                netz_zaehler["pflege_ohne_kontakt_24h"] = int(pfl_ohne_kontakt.sum())
        if heime:
            notruf |= akut_schwer & im_heim & da           # G2: Das Heimpersonal setzt den Notruf ab
        if kritis:
            # G5: fällige Dialyse. Mit Auto (Angehörige/Taxi) erreichbar, Zentrum hat Notstrom;
            # ohne Auto nach dialyse_toleranz Stunden ein schwerer Akutfall (Krankentransport nötig)
            faellig = dialyse & da & (h >= dialyse_faellig)
            erreicht = faellig & (pop["auto"] == 1) & ~akut
            dialyse_faellig = np.where(erreicht, h + sz["dialyse_intervall"], dialyse_faellig)
            kritisch = faellig & ~erreicht & (h >= dialyse_faellig + sz["dialyse_toleranz"]) & ~akut
            if kritisch.any():
                akut |= kritisch; akut_schwer |= kritisch
                notruf |= kritisch & (hat_netz | im_heim)
                dialyse_faellig = np.where(kritisch, h + sz["dialyse_intervall"], dialyse_faellig)
                dialyse_verpasst += int(kritisch.sum())
        # Rettungsdienst: Kapazität sammelt sich je Stunde an; die ältesten Notrufe zuerst
        wartend_rd = np.flatnonzero(notruf & akut_schwer)
        if pool_rd:
            # 2d (4.1): RTW-Pool. Jedes Fahrzeug hat eine Uhrzeit „frei ab“. Wartende Notrufe in der
            # Reihenfolge RD1 vor RD2, darin die ältesten zuerst; ein Fahrzeug nimmt den Einsatz, wenn es
            # in dieser Stunde frei wird. Bindung = Anfahrt + Versorgung + (Fahrt zur Klinik + Übergabe
            # + Rückfahrt, aus rd_dauer) – Fahrzeiten × fahrzeit_faktor_ausfall.
            nacht_rd = ist_nacht(sz, h)
            zahl = (sz["rtw_nacht"] if nacht_rd else sz["rtw_tag"]) + (
                sz["rtw_verstaerkung"] if h >= sz["rtw_verstaerkung_ab_h"] else 0)
            # Gatter (DISruptionMap-Stil): Sprit = eigener Tank ODER Tankstelle offen
            tank_offen = (not strom_zu["tanken"]) and lager["tanken"] >= 1
            if h > sz["rtw_sprit_h"] and not tank_offen:
                zahl = zahl * sz["rtw_ohne_sprit"]
            zahl = max(1, int(round(zahl * skala)))
            if rtw_frei_ab is None or len(rtw_frei_ab) != zahl:
                alt = [] if rtw_frei_ab is None else sorted(rtw_frei_ab)
                rtw_frei_ab = np.array((alt + [float(h)] * zahl)[:zahl])   # Fahrzeuge kommen/gehen
            notruf_seit = np.where(notruf & akut_schwer & (notruf_seit < 0), float(h), notruf_seit)
            reihe = wartend_rd[np.lexsort((rng_d.random(len(wartend_rd)), notruf_seit[wartend_rd],
                                           ~rd1[wartend_rd]))]
            f_aus = sz["fahrzeit_faktor_ausfall"]
            passt = []
            for i in reihe:
                k_rtw = int(np.argmin(rtw_frei_ab))
                start = max(rtw_frei_ab[k_rtw], float(h))
                if start >= h + 1:
                    break
                dauer = ((sz["rd_anfahrt_min"] * f_aus + sz["rd_versorgung_min"]) / 60.0
                         + (rd_dauer[i] - sz["rd_uebergabe_min"] / 60.0) * f_aus + sz["rd_uebergabe_min"] / 60.0)
                rtw_frei_ab[k_rtw] = start + dauer
                passt.append(i)
                warte = start - notruf_seit[i]
                kz_2d["rd_wartestunden"] += warte
                kz_2d["rd_ueber_1h"] += int(warte > 1.0)
                kz_2d["rd1_einsaetze"] += int(rd1[i])
            # Abschlussprüfung: Verlegungen und Krankentransporte als Grundlast (Poisson je Stunde),
            # nach den Notrufen (planbar), älteste zuerst. Sie binden RTW, ohne Patienten im Modell.
            transport_seit.extend([h] * int(rng_d.poisson(sz["rd_transporte_je_h_100k"] * n / 100000.0)))
            while transport_seit:
                k_rtw = int(np.argmin(rtw_frei_ab))
                start = max(rtw_frei_ab[k_rtw], float(h))
                if start >= h + 1:
                    break
                transport_seit.pop(0)
                rtw_frei_ab[k_rtw] = start + sz["rd_transport_dauer_h"] * sz["fahrzeit_faktor_ausfall"]
                kz_2d["rd_transporte"] += 1
            kz_2d["rd_transporte_offen"] = len(transport_seit)
            passt = np.array(passt, int)
            if len(passt):
                akut[passt] = False; akut_schwer[passt] = False; notruf[passt] = False
                notruf_seit[passt] = -1.0; rd1[passt] = False
            rd_einsaetze = len(passt)
            kz_2d["rd_einsaetze"] += rd_einsaetze
        elif kritis:
            # G1: Guthaben in RTW-Stunden; jeder Einsatz kostet seine Fahrzeit (Klinik außerhalb)
            ref = sz["rd_referenz_dauer"]
            rd_guthaben = min(rd_guthaben + sz["rettungsdienst_pro_stunde"] * ref, 5.0 * f_ew * ref)
            reihe = rng_v2.permutation(wartend_rd)
            passt = reihe[np.cumsum(rd_dauer[reihe]) <= rd_guthaben]
            if len(passt):
                akut[passt] = False; akut_schwer[passt] = False; notruf[passt] = False
                rd_guthaben -= float(rd_dauer[passt].sum())
            rd_einsaetze = len(passt)
        else:
            rd_guthaben = min(rd_guthaben + sz["rettungsdienst_pro_stunde"], 5.0 * f_ew)   # Puffer höchstens 5 (je 2.500 Ew.)
        if kritis:
            pass                                        # schon oben (G1) erledigt
        elif len(wartend_rd) and rd_guthaben >= 1:
            k = min(int(rd_guthaben), len(wartend_rd))
            abgeholt = rng.choice(wartend_rd, k, replace=False)
            akut[abgeholt] = False; akut_schwer[abgeholt] = False; notruf[abgeholt] = False
            rd_guthaben -= k
            rd_einsaetze = k
        else:
            rd_einsaetze = 0
        if sz["feuerwehr_geteilt"]:
            # G4-Rückkopplung: wartende schwere Notrufe + Transporte dieser Stunde, je 2.500 Ew.
            sz["_offene_einsaetze"] = (int((notruf & akut_schwer).sum()) + rd_einsaetze) / f_ew
        if pool_fw:
            # 2d (4.3): Feuerwehr als gemeinsamer Personalpool (alles je 2.500 Ew.). Verfügbar = Kräfte
            # × (1 − selbst betroffen) × Alarmierung (Anlauf über fw_alarm_h Stunden; ohne Mobilfunk
            # doppelt so lange) × Schichtbetrieb (ab fw_schicht_ab_h nur die Hälfte gleichzeitig).
            netz_anteil = float(hat_netz[da].mean()) if da.any() else 0.0
            alarm_h = sz["fw_alarm_h"] * (2 if netz_anteil < 0.5 else 1)
            verf = (sz["fw_kraefte_je_2500"] * (1 - sz["fw_betroffen"]) * min(1.0, h / alarm_h)
                    * (0.5 if h >= sz["fw_schicht_ab_h"] else 1.0))
            # Vorrangfolge: 1) Lebensrettung/Brand/CO (steigt mit dem Kältegrad), 2) Notstrom für Heime,
            # 3) Leuchtturm (Rest), 4) technische Hilfe, 5) Wärmestube (über den Leuchtturm-Faktor)
            g_mittel = float(grad[da].mean()) if da.any() else 0.0
            brand_rate = sz["fw_brand_je_h_100k"] * 0.025 * (1 + 2 * g_mittel)     # je 2.500 Ew. und Stunde
            last1 = brand_rate * sz["fw_kraefte_je_brand"] * sz["fw_brand_dauer_h"]
            kz_2d["fw_brand"] += brand_rate * f_ew
            rest = max(verf - last1, 0.0)
            # Nachprüfung R3: Heime aus kritis.json, je Heim fw_kraefte_je_heim Kräfte; so viele Heime,
            # wie der Rest trägt (feste Reihenfolge). Ein Aggregat kann ausfallen (je Stunde
            # fw_aggregat_ausfall_h) und läuft nach fw_aggregat_diesel_h nur mit offener Tankstelle.
            heime_jetzt = 0
            ok_heim = np.zeros(max(n_heime, 1), bool)
            if n_heime and h >= sz["fw_notstrom_heime_ab_h"]:
                je_heim = sz["fw_kraefte_je_heim"] / f_ew
                tank_offen_fw = (not strom_zu["tanken"]) and lager["tanken"] >= 1
                aggregat_kaputt |= (aggregat_seit >= 0) & (rng_d.random(len(aggregat_kaputt)) < sz["fw_aggregat_ausfall_h"])
                for k_h in range(n_heime):
                    if rest < je_heim:
                        break
                    rest -= je_heim
                    if aggregat_seit[k_h] < 0:
                        aggregat_seit[k_h] = h
                    diesel_ok = (h - aggregat_seit[k_h] < sz["fw_aggregat_diesel_h"]) or tank_offen_fw
                    if not diesel_ok and sz["fw_diesel_nachschub"]:
                        # Abschlussprüfung: Diesel-Nachschub über BOS aus eigener Reserve, kostet Kräfte
                        je_diesel = sz["fw_diesel_kraefte_je_heim"] / f_ew
                        if rest >= je_diesel:
                            rest -= je_diesel
                            diesel_ok = True
                    ok_heim[k_h] = diesel_ok and not aggregat_kaputt[k_h]
                heime_jetzt = int(ok_heim[:n_heime].sum())
            heim_versorgt = im_heim & ok_heim[np.maximum(heim_nr, 0)]
            kz_2d["fw_heime_versorgt"] = max(kz_2d["fw_heime_versorgt"], heime_jetzt)
            kz_2d["fw_heim_stunden"] = kz_2d["fw_heim_stunden"] + heime_jetzt   # Aggregat-Stunden
            soll = (sz["kapazitaet"]["anlaufstelle"] / (sz["kraefte_kapazitaet"] * sz["einwohner_faktor"])
                    * warnkapazitaet_faktor(sz, "anlaufstelle", h))
            lt = min(1.0, rest / soll) if soll > 0 else 1.0
            sz["_lt_faktor"] = lt
            kz_2d["fw_lt_faktor_min"] = min(kz_2d["fw_lt_faktor_min"], lt)
        # B10: Geräteakku läuft ab (Laden am Leuchtturm setzt ihn zurück, siehe Bedienung)
        geraet_rest = np.where(pop["strom_geraet"] == 1, np.maximum(geraet_rest - 1, 0), geraet_rest)
        # Dauermedikation: Vorrat (Tage laut Survey) läuft ab -> muss zur Apotheke
        med_stunden = np.maximum(med_stunden - 1.0, 0)
        med_leer = (pop["medikamente"] == 1) & (med_stunden <= 0) & da
        # Nachtrag 10: Wie lange ist jemand schon am Stück in der Lücke? (Versorgungsmaß)
        luecke_dauer = np.where(luecke & da, luecke_dauer + 1, 0)
        je_luecke_lang |= luecke_dauer >= sz["versorgung_luecke_stunden"]
        p = np.where((h < ruhe_bis) & ~luecke, 0.0, p)
        # Während der Informationssuche geht man nicht los (außer im Notfall)
        p = np.where((h < info_bis) & ~luecke, 0.0, p)
        hortend = ist["horten"]
        # Notfall: Vorrat aufgebraucht. (Die Stromabhängigkeit eines medizinischen Geräts
        # erhöht die Dringlichkeit schon über den geschätzten Koeffizienten strom_geraet;
        # nach Akku-Ende zieht es diese Agenten zur Anlaufstelle, siehe Zielwahl.)
        geraet_not = (pop["strom_geraet"] == 1) & (geraet_rest <= 0)   # B10: Zustand statt Uhrzeit
        # Nachtrag 10: auch akuter Fall, Medikamente leer. Wer schon einen Notruf abgesetzt hat,
        # wartet zu Hause auf den Rettungsdienst (geht nicht selbst los).
        akut_los = akut & ~notruf
        notfall = luecke | akut_los | med_leer
        # Medizinisch dringend (darf den Notdienst nutzen): Vorrat aufgebraucht UND ein
        # medizinischer Grund (Medikamente, Gerät mit Strombedarf) oder Notfall nach Verdrängen.
        # Wer nur Lebensmittel braucht, wartet auf die reguläre Öffnung.
        med = (pop["medikamente"] == 1) | (pop["strom_geraet"] == 1) | je_verdraengt
        dringend_med = (luecke & med) | akut_los | med_leer
        # Statistikprüfung S4 (Nachtrag 10): Das Hazardmodell ist für das ERSTE Losgehen geschätzt
        # (Risiko-Set bis zum ersten Ja). Für Folgegänge gibt es keine Daten. Darum: Wer schon
        # einmal versorgt wurde, geht nur wieder los, wenn der Bedarf es verlangt – Vorrat oder
        # Wasser unter folge_schwelle_tage (dann mit folge_rate je Stunde) oder ein Notfall.
        # Alt (Erstereignis-Rate auch für jeden weiteren Gang): folgegang_modus = "hazard".
        if sz["folgegang_modus"] == "bedarf":
            knapp = ((vorrat < sz["folge_schwelle_tage"] * 24)
                     | (~hat_wasser & (wasser < sz["folge_schwelle_tage"] * 24)))
            p = np.where(je_versorgt, np.where(knapp, sz["folge_rate"], 0.0), p)
        p = np.where(notfall, np.maximum(p, sz["not_wahrscheinlichkeit"]), p)
        # Tagesrhythmus: nachts geht kaum jemand los (auch im Notfall wartet man bis zum Morgen)
        # Kettenprüfung B7: Ein akuter Fall wartet nicht bis zum Morgen (Fieber beim Kind, Sturz)
        p_akut = p.copy()
        if nacht:
            p = p * sz["nacht_faktor"]
        elif uhrzeit(sz, h) is not None and not (sz["tag_von_uhr"] <= uhrzeit(sz, h) < sz["tag_bis_uhr"]):
            # Nachtrag 10 (Review 3, T7): Dämmerung/Dunkelheit ohne Straßenlicht dämpft
            p = p * sz["dunkel_faktor"]
        p = np.where(akut_los, p_akut, p)
        # In der Wärmestube (B5) geht man nirgends sonst hin
        p = np.where(h < waerme_bis, 0.0, p)
        if heime:
            p = np.where(im_heim, 0.0, p)                  # G2: Heimbewohner gehen nicht selbst los

        # 6) Würfeln – nur wer da ist und nicht schon in einer Schlange steht
        neu = da & ~wartet & (rng.random(n) < p)
        # Informationssuchende mit Quelle Anlaufstelle stellen sich dort an (eigene Nachfrage)
        info_neu = da & ~wartet & ~neu & (info_bis == h + sz["info_dauer"]) & (info_quelle == "anlaufstelle")

        # 7) Ziel wählen (multinomiales Logit; "einkaufen" ist die Referenz mit Nutzen 0)
        abreise_jetzt = np.zeros(n, bool)
        neu_in_schlange = np.zeros(n, bool)
        hort_jetzt = neu & hortend & ~notfall
        # Hortkäufe nur, wenn Supermarkt bzw. Tankstelle offen sind; sonst wartet man
        if oeffnung["einkaufen"] == 0:
            neu &= ~hort_jetzt
            hort_jetzt[:] = False
        if neu.any():
            nutzen = [np.zeros(neu.sum())]
            for a in aktionen[1:]:
                u_a = np.zeros(neu.sum())
                for merkmal, koeff in param["aktion"][a].items():
                    if merkmal == "Intercept":
                        u_a = u_a + koeff
                    elif merkmal == "log_stunde":
                        u_a = u_a + koeff * np.log(h)
                    else:
                        u_a = u_a + koeff * pop[merkmal][neu]
                # Kälte in der eigenen Wohnung (Nachtrag 8): wirkt über den Kältegrad
                if a == "apotheke_arzt":
                    u_a = u_a + sz["kaelte_arzt_bonus"] * 2 * grad_kalt[neu]
                if a == "anlaufstelle":
                    u_a = u_a + sz["kaelte_waerme_bonus"] * grad[neu]
                if a == ABREISE:
                    u_a = u_a + sz["kaelte_abreise_bonus"] * grad[neu]
                if a == "anlaufstelle":
                    u_a = u_a + sz["netz_anlaufstelle_bonus"] * netz_weg[neu]
                    u_a = u_a + sz["wasser_anlaufstelle_bonus"] * ohne_wasser[neu]   # Trinkwasser
                if a == "apotheke_arzt":
                    u_a = u_a + sz["netz_arzt_bonus"] * netz_weg[neu]
                if a == "apotheke_arzt":
                    # Notfall nach Verdrängen: häufiger gesundheitliche Folgen
                    u_a = u_a + sz["verdraengen_arzt_bonus"] * (je_verdraengt & (vorrat <= 0))[neu]
                if a == "anlaufstelle":
                    # Kalibrierung an Berlin Sept. 2025 (Nachtrag 10): Verschiebung des Nutzens
                    u_a = u_a + sz["anlaufstelle_verschiebung"]
                    u_a = u_a + sz["strom_geraet_bonus"] * geraet_not[neu]   # Strom fürs Gerät
                    # Akutfall ohne Netz: Notruf nur am Leuchtturm (Nachtrag 10)
                    u_a = u_a + sz["akut_arzt_bonus"] * (akut_los & akut_schwer & netz_weg)[neu]
                    # Wer die Leuchttürme nicht kennt (nicht gewarnt, nicht aus eigenem Wissen)
                    u_a = u_a - sz["anlaufstelle_unbekannt_malus"] * (~kennt_anlauf)[neu]
                if a == "apotheke_arzt":
                    u_a = u_a + sz["akut_arzt_bonus"] * ((akut_los & ~akut_schwer) | med_leer)[neu]
                if a in oeffnung:
                    # Ausverkauft in der Vorstunde: spricht sich herum
                    if ausverkauft_vor[a]:
                        u_a = u_a - sz["ausverkauft_malus"]
                    # Nutzen der Warnung: Wer sie verstanden hat, weiß, wo Hilfe ist, und
                    # meidet Services, die gerade überlastet sind
                    if sz["warnung_ab"] is not None and h >= sz["warnung_ab"]:
                        vs = verstanden[neu].astype(float)
                        u_a = u_a + sz["warnung_lenkung"].get(a, 0.0) * vs
                        if stau_vor[a]:
                            u_a = u_a - sz["warnung_stau_malus"] * vs
                if a in strom_zu and strom_zu[a]:
                    u_a = np.full_like(u_a, -np.inf)                # dunkel, geschlossen
                if a in ("tanken", "apotheke_arzt"):
                    u_a = u_a - sz["ohne_geld_malus"] * kein_geld[neu]
                if a in param.get("verfuegbarkeit", {}):
                    # Review 2 (K6): z. B. tanken nur mit Auto
                    u_a = np.where(pop[param["verfuegbarkeit"][a]][neu] == 1, u_a, -np.inf)
                if a == ABREISE:
                    # Förderer/Hindernisse: Wegfahren nur mit Auto oder Bus, nicht mit Pflegeverantwortung
                    # B17: Busse fahren im Blackout nur als angekündigter Shuttle (Depot-Diesel,
                    # Ampeln aus); Bahnen gar nicht. Sonst nur mit eigenem Auto.
                    bus_faehrt = sz["bus_shuttle_ab"] is not None and h >= sz["bus_shuttle_ab"]
                    kann = (((pop["auto"] == 1) | ((pop["bus"] == 1) & bus_faehrt)) & (pop["pflege"] == 0)
                            & darf_abreisen
                            & (nm["verwandte_ausserhalb"][hh_n] if mit_netz else True))[neu]
                    u_a = np.where(kann, u_a, -np.inf)
                nutzen.append(u_a)
            # Referenz "einkaufen": Malus/Sperre wie bei den anderen Services
            u0 = nutzen[0] - sz["ohne_geld_malus"] * kein_geld[neu]
            if strom_zu["einkaufen"]:
                u0 = np.full_like(u0, -np.inf)
            if ausverkauft_vor["einkaufen"]:
                u0 = u0 - sz["ausverkauft_malus"]
            if sz["warnung_ab"] is not None and h >= sz["warnung_ab"] and stau_vor["einkaufen"]:
                u0 = u0 - sz["warnung_stau_malus"] * verstanden[neu]
            nutzen[0] = u0
            nutzen = np.vstack(nutzen).T
            # Ist für jemanden alles gesperrt (kommt praktisch nicht vor, die Anlaufstelle ist
            # rund um die Uhr offen), bleibt er zuhause
            nichts = ~np.isfinite(nutzen.max(1))
            nutzen[nichts] = 0.0
            w = np.exp(nutzen - nutzen.max(1, keepdims=True))   # Softmax, numerisch stabil
            w /= w.sum(1, keepdims=True)
            ziel[neu] = (rng.random((neu.sum(), 1)) > w.cumsum(1)).sum(1)
            if nichts.any():
                i_neu = np.flatnonzero(neu)
                neu[i_neu[nichts]] = False
                hort_jetzt[i_neu[nichts]] = False
            # Ziel außerhalb der Öffnungszeit (Öffnungszeiten sind bekannt): Man wartet, bis es
            # öffnet, statt woanders hinzugehen -> diese Stunde kein Gang, nächste Stunde neu
            # entscheiden. Den Notdienst (Rest-Kapazität) nutzt nur, wer medizinisch dringend ist.
            zu = np.isin(ziel, [aktionen.index(a) for a in services if oeffnung[a] == 0])
            notdienst = np.isin(ziel, [aktionen.index(a) for a in services if 0 < oeffnung[a] < 1])
            wartet_auf_oeffnung = neu & (zu | (notdienst & ~dringend_med))
            neu &= ~wartet_auf_oeffnung
            hort_jetzt &= neu
            # Hortkäufe: Supermarkt, mit Auto zum Teil Tankstelle (Kanister)
            if hort_jetzt.any():
                ziel[hort_jetzt] = np.where(hat_auto[hort_jetzt] & (not strom_zu["tanken"])
                                            & (rng.random(hort_jetzt.sum()) < sz["horten_tanken_anteil"]),
                                            i_tanken, i_einkaufen)
            hort_gang[neu] = hort_jetzt[neu]
            je_los |= neu

            will_abreisen = neu & (ziel == i_abreise)
            erst_tanken = (will_abreisen & hat_auto & (oeffnung["tanken"] > 0) & (not strom_zu["tanken"])
                           & (rng.random(n) < sz["abreise_tanken_anteil"]))
            if sz["tank_modul"]:
                # 2c: Wer nicht genug Sprit hat, MUSS erst tanken; ist die Tankstelle zu, bleibt er
                tank_fehlt = will_abreisen & hat_auto & ~tank_genug
                kann_tanken = bool(oeffnung["tanken"] > 0) and not strom_zu["tanken"]   # Python-bool (kein ~ darauf!)
                if kann_tanken:
                    erst_tanken = erst_tanken | tank_fehlt
                else:
                    erst_tanken = np.zeros(n, bool)
                    will_abreisen = will_abreisen & ~tank_fehlt
            ziel[erst_tanken] = i_tanken
            will_weg[erst_tanken] = True
            abreise_jetzt = will_abreisen & ~erst_tanken
            neu_in_schlange = neu & ~abreise_jetzt
            if sz["tank_modul"]:
                # 2c, Nachprüfung T1: Wer abreisen will, zu wenig Sprit hat und die Tankstelle zu
                # findet, bleibt zu Hause (keine Schlange „gebiet_verlassen“); er kann es später erneut wollen.
                neu_in_schlange &= ~(ziel == i_abreise)
            verlauf[f"nachfrage_{ABREISE}"].append(int(will_abreisen.sum()))
        else:
            verlauf[f"nachfrage_{ABREISE}"].append(0)
        # Informationssuche an der Anlaufstelle
        ziel[info_neu] = i_anlauf
        info_gang[info_neu] = True
        hort_gang[info_neu] = False
        neu_in_schlange |= info_neu
        wartet |= neu_in_schlange
        wartezeit[neu_in_schlange] = 0
        if sz["notruf_vorrang"]:
            # 2c: Vorrang für Notfälle. Wer mit schwerem Akutfall am Leuchtturm ansteht, wird
            # sofort gesehen: Notruf per Funk beim Eintreffen (vorher erst nach der Bedienung).
            if pool_fw:
                # 2d: Notrufannahme braucht Personal – mit Wahrscheinlichkeit = Leuchtturm-Faktor
                notruf |= wartet & (ziel == i_anlauf) & akut_schwer & (rng_d.random(n) < sz.get("_lt_faktor", 1.0))
            else:
                notruf |= wartet & (ziel == i_anlauf) & akut_schwer
        verlauf["neu_in_schlange"].append(int(neu_in_schlange.sum()))
        verlauf["nachfrage_maladaptiv"].append(int((neu_in_schlange & hort_gang).sum()))
        verlauf["info_anlaufstelle"].append(int(info_neu.sum()))
        for a in services:
            verlauf[f"autofahrten_{a}"].append(
                int((neu_in_schlange & hat_auto & (ziel == aktionen.index(a))).sum()))

        # 8) Versorgung mit Kapazitätsgrenze (nur die 4 Services mit Schlange)
        bedient_jetzt = np.zeros(n, bool)
        abgewiesen = np.zeros(n, bool)
        ohne_geld_jetzt = np.zeros(n, bool)
        for a in services:
            i = aktionen.index(a)
            kandidaten = rng.permutation(np.flatnonzero(wartet & (ziel == i)))   # zufällige Reihenfolge
            kap = kapazitaet_effektiv(sz, a, h)
            # Außerhalb der regulären Öffnungszeit (Notdienst): bedient wird nur, wer medizinisch
            # dringend ist (siehe dringend_med); die anderen gehen heim und kommen zur Öffnung wieder
            geschlossen = oeffnung[a] < 1
            if geschlossen and len(kandidaten):
                dringend = dringend_med[kandidaten]
                heim = kandidaten[~dringend]
                kandidaten = kandidaten[dringend]
            else:
                heim = kandidaten[:0]
            # Aufwand je Person: 1 Platz, Informationssuchende an der Anlaufstelle weniger
            aufwand = np.where(info_gang[kandidaten], sz["info_aufwand"], 1.0)
            if modul_b and "kapazitaet" in mb_aus:
                # Modul B, Kapazitäts-Weg aus: Vorsorgende (b_var) stehen so oft an wie vergleichbare
                # Nicht-Vorsorgende (mittlere Rate dieser Stunde) und belegen Plätze und Lager
                # („Phantomnachfrage“, Mittelwert-Näherung). Ihr eigener Nutzen bleibt.
                ohne = da & ~bbk
                # Rate NEUER Gänge dieser Stunde (nicht der Wartenden, sonst zählte die Schlange doppelt)
                rate_a = float((neu_in_schlange & (ziel == i) & ohne).sum()) / max(int(ohne.sum()), 1)
                phantom = float((b_var & da).sum()) * rate_a
                k_real = len(kandidaten)
                if phantom > 0 and k_real + phantom > 0:
                    bedient_ph = min(phantom, kap * phantom / (k_real + phantom))
                    kap = max(kap - bedient_ph, 0.0)
                    if a != "anlaufstelle" and np.isfinite(lager[a]):
                        lager[a] = max(lager[a] - bedient_ph * float(lager_verbrauch(sz, False)), 0.0)
                    modulb_phantom[a] = modulb_phantom.get(a, 0.0) + bedient_ph
            # Kettenprüfung B2/B3/B8/B9: Bezahlen VOR der Ware. Kosten: Supermarkt, Tankstelle und
            # rezeptfreie Käufe in der Apotheke. Arzt, Rezept (Versichertenkarte/Papierrezept) und
            # Akutfall kosten nichts. Karte geht nur, wo der Laden Notstrom hat (Diesel läuft) UND
            # der Mast am Ort läuft (Mast am Wohnort als Näherung); sonst nur bar. Bargeld ist ein
            # Zustand und wird abgezogen. Wer nicht zahlen kann, belegt Kassenzeit, nimmt aber nichts mit.
            if a in ("einkaufen", "tanken", "apotheke_arzt"):
                rezept = (akut_los | med_leer)[kandidaten] if a == "apotheke_arzt" else np.zeros(len(kandidaten), bool)
                sf = stromfaktor(sz, a, h)
                diesel_da = (sz["notstrom_stunden"] is None or h <= sz["notstrom_stunden"]
                             or a in sz.get("diesel_nachschub", []))
                p_kartenkasse = (sz["notstrom_anteil"][a] / sf) if (diesel_da and sf > 0) else 0.0
                karte_k = (mast_an[kandidaten] & (rng.random(len(kandidaten)) < p_kartenkasse)
                           if sz["karte_braucht_netz"] else np.ones(len(kandidaten), bool))
                bar_k = bargeld[kandidaten] >= sz["einkauf_kosten_euro"]
                anschreiben = rng.random(len(kandidaten)) < sz["ohne_bargeld_erfolg"]
                zahlt_k = rezept | karte_k | bar_k | anschreiben
            else:
                rezept = np.zeros(len(kandidaten), bool)
                karte_k = bar_k = np.zeros(len(kandidaten), bool)
                zahlt_k = np.ones(len(kandidaten), bool)
            # Lager: Auskünfte verbrauchen nichts, Hortkäufe mehr als ein normaler Einkauf,
            # wer nicht zahlen kann, nimmt nichts mit
            verbrauch = np.where(info_gang[kandidaten] | ~zahlt_k, 0.0, lager_verbrauch(sz, hort_gang[kandidaten]))
            ok = (np.cumsum(aufwand) <= kap + 1e-9) & (np.cumsum(verbrauch) <= lager[a] + 1e-9)
            bedient = kandidaten[ok]
            lager[a] -= verbrauch[ok].sum()
            ohne_geld_jetzt[bedient] = ~zahlt_k[ok]
            # Bargeld abziehen, wer bar zahlt (Karte zuerst, wenn sie geht; Rezept kostet nichts)
            bar_zahlt = bedient[(bar_k & ~karte_k & ~rezept & zahlt_k)[ok]]
            bargeld[bar_zahlt] -= sz["einkauf_kosten_euro"]
            bedient_jetzt[bedient] = True
            # Geschlossen oder ausverkauft: wer noch ansteht, geht unversorgt heim
            leer = lager[a] < 1
            if geschlossen or leer:
                rest = np.concatenate([kandidaten[~ok] if (leer or oeffnung[a] == 0) else kandidaten[:0], heim])
                abgewiesen[rest] = True
                wartet[rest] = False
                will_weg[rest] = False
                hort_gang[rest] = False
                if geschlossen:     # wieder versuchen, wenn regulär geöffnet ist
                    h2 = h + 1
                    while h2 < h + 25 and oeffnungsfaktor(sz, a, h2) < 1:
                        h2 += 1
                    ruhe_bis[rest] = h2
                else:
                    ruhe_bis[rest] = h + 1 + sz["ruhe_nach_aufgeben"]
            n_abgew = int(abgewiesen[kandidaten].sum()) + len(heim)
            verlauf[f"abgewiesen_{a}"].append(n_abgew)
            verlauf[f"nachfrage_{a}"].append(len(kandidaten) + len(heim))
            verlauf[f"schlange_{a}"].append(len(kandidaten) - len(bedient) - int(abgewiesen[kandidaten].sum()))
            # Kritikalität: Nachfrage / Kapazität. Außerhalb der Öffnungszeit zählt nur die
            # dringende Nachfrage am Notdienst (die übrigen sind abgewiesen, nicht Überlast).
            # Kapazität 0 ohne leeres Lager (Leuchtturm noch nicht besetzt, dunkel) zählt wie
            # Ladenschluss: K = 0 statt künstlicher Spitzen (Validierung, Nachtrag 11)
            k_zu = oeffnung[a] == 0 or (kap == 0 and not leer)
            verlauf[f"kritikalitaet_{a}"].append(0.0 if k_zu else aufwand.sum() / max(kap, 1))
            verlauf[f"bedient_{a}"].append(len(bedient))
            verlauf[f"kapazitaet_eff_{a}"].append(kap if not leer else 0)
            verlauf[f"lager_{a}"].append(float(lager[a]) if np.isfinite(lager[a]) else np.nan)
            ausverkauft_vor[a] = bool(leer)
            eingeschraenkt_vor[a] = bool(leer or stromfaktor(sz, a, h) < 1)
            stau_vor[a] = bool(oeffnung[a] == 0 or verlauf[f"kritikalitaet_{a}"][-1] > 1)
        abreise_nach_tanken = bedient_jetzt & will_weg
        abreise_jetzt |= abreise_nach_tanken
        will_weg[abreise_nach_tanken] = False
        # Informationssuchende an der Anlaufstelle: erfahren dort die Warnung (Aushang,
        # Personal), füllen aber keinen Vorrat auf und brauchen keine Ruhephase
        info_fertig = bedient_jetzt & info_gang
        if warnung_aktiv and info_fertig.any():
            neu_empfangen(info_fertig, "info")
        info_gang[info_fertig] = False
        # Bediente (die bleiben): Vorrat auffüllen, zurück nach Hause
        bleibt = bedient_jetzt & ~abreise_jetzt & ~info_fertig
        # Bezahlen (Nachtrag 9): Supermarkt, Tankstelle, Apotheke kosten Geld. Geldautomaten
        # gehen nicht; Karte nur, wo der Mast am Standort läuft (Wahrscheinlichkeit = Netzanteil).
        # Ohne Bargeld und Karte klappt es nur zu ohne_bargeld_erfolg (anschreiben, leihen).
        # (seit der Kettenprüfung schon in der Bedienschleife entschieden, siehe oben)
        ohne_geld = bleibt & ohne_geld_jetzt
        verlauf["kauf_ohne_geld"].append(int(ohne_geld.sum()))
        ruhe_bis[ohne_geld] = h + 1 + sz["ruhe_nach_aufgeben"]
        kein_geld |= ohne_geld
        bleibt = bleibt & ~ohne_geld
        am_turm = bedient_jetzt & (ziel == i_anlauf)
        je_anlauf |= am_turm
        # B21: Laden am Leuchtturm braucht Zeit und Steckplätze: + leuchtturm_laden je Besuch
        akku[am_turm] = np.minimum(akku[am_turm] + sz["leuchtturm_laden"], 1.0)
        # B6: Wer mit dem Auto unterwegs war, hat dabei das Handy geladen
        gefahren = (bedient_jetzt | abreise_jetzt) & hat_auto
        akku[gefahren] = np.minimum(akku[gefahren] + sz["auto_laden_pro_fahrt"], 1.0)
        # B10: Gerät am Leuchtturm geladen
        if einsatz:
            m_lade = am_turm & (pop["strom_geraet"] == 1)
            geraet_rest[m_lade] = geraet_kap[m_lade]           # R1: eigene Kapazität
        else:
            geraet_rest[am_turm & (pop["strom_geraet"] == 1)] = sz["geraet_akku_stunden"]
        i_apo = aktionen.index("apotheke_arzt")
        an_apo = bedient_jetzt & (ziel == i_apo) & ~ohne_geld_jetzt
        # Leichter Akutfall: beim Arzt/in der Apotheke gelöst (kostet nichts, B3)
        akut[an_apo & ~akut_schwer] = False
        # B4: Schwerer Fall am Leuchtturm: dort wird der Notruf abgesetzt (Funk), gelöst ist er
        # erst, wenn der Rettungsdienst kommt. Schwerer Fall beim Arzt: Arzt ruft den Rettungsdienst.
        notruf[(am_turm | an_apo) & akut_schwer] = True
        med_stunden[an_apo & (pop["medikamente"] == 1)] += sz["medikamente_nachkauf_tage"] * 24
        # B1: Lebensmittel gibt es nur im Supermarkt (und Notverpflegung am Leuchtturm), Wasser im
        # Supermarkt (Flaschen) und am Leuchtturm (Trinkwasserausgabe); Apotheke und Tankstelle
        # füllen nichts davon auf.
        im_laden = bleibt & (ziel == i_einkaufen)
        wasser[im_laden | (bleibt & (ziel == i_anlauf))] += sz["nachkauf_tage"] * 24
        vorrat[im_laden] += sz["nachkauf_tage"] * 24
        vorrat[bleibt & (ziel == i_anlauf) & (vorrat <= 0)] += sz["nachkauf_tage"] * 24   # Notverpflegung
        # B5: Wärmestube ist ein Aufenthalt mit Plätzen. Wer friert und am Leuchtturm bedient
        # wurde, bleibt 4–8 h, solange Plätze frei sind (Anliegen/h und Plätze sind zwei Kapazitäten).
        drin = (h < waerme_bis) & ~weg
        plaetze = (sz["waerme_plaetze"] if not (sz["feuerwehr_geteilt"] or sz["fw_pool"])
                   else int(round(sz["waerme_plaetze"] * feuerwehr_faktor(sz, h))))   # G4: Personal geteilt
        frei = max(plaetze - int(drin.sum()), 0)
        friert = np.flatnonzero(am_turm & (grad > 0) & ~info_fertig)
        rein = rng.permutation(friert)[:frei]
        waerme_bis[rein] = h + 1 + rng.integers(sz["waerme_dauer_min"], sz["waerme_dauer_max"] + 1, len(rein))
        waerme_abgewiesen = len(friert) - len(rein)
        vorrat[im_laden & hort_gang] += sz["horten_extra_tage"] * 24    # Hortkauf: mehr als nötig
        ruhe_bis[bleibt] = h + 1 + ruhezeit(sz, rng, vorrat[bleibt])
        hort_gang[bedient_jetzt] = False
        wartet[bedient_jetzt] = False
        je_versorgt |= bedient_jetzt & ~info_fertig & ~ohne_geld
        if hh is not None and abreise_jetzt.any():
            # Der ganze Haushalt fährt mit: Mitglieder, die gerade anstehen, verlassen die Schlange
            hh_fahren = np.zeros(hh.max() + 1, bool)
            hh_fahren[hh[abreise_jetzt]] = True
            mit = hh_fahren[hh] & ~weg & ~abreise_jetzt
            wartet[mit] = False
            will_weg[mit] = False
            abreise_jetzt = abreise_jetzt | mit
        weg |= abreise_jetzt
        # Ein Auto je abreisendem Haushalt (mit Haushalts-ID), sonst je Person wie bisher
        _fahrer = abreise_jetzt & hat_auto
        verlauf[f"autofahrten_{ABREISE}"].append(int(len(np.unique(hh[_fahrer])) if hh is not None
                                                     else _fahrer.sum()))
        verlauf["autofahrten"].append(sum(verlauf[f"autofahrten_{a}"][-1] for a in aktionen))
        draussen = bedient_jetzt | wartet | abreise_jetzt
        zuletzt_draussen[draussen] = h
        wartezeit[wartet] += 1
        gibt_auf = wartet & (wartezeit >= sz["geduld_stunden"])
        for a in services:
            verlauf[f"aufgegeben_{a}"].append(int((gibt_auf & (ziel == aktionen.index(a))).sum()))
        wartet[gibt_auf] = False
        will_weg[gibt_auf] = False
        hort_gang[gibt_auf] = False
        info_gang[gibt_auf] = False
        ruhe_bis[gibt_auf] = h + 1 + sz["ruhe_nach_aufgeben"]

        da = ~weg
        anw = max(da.sum(), 1)
        verlauf["stunde"].append(h)
        verlauf["anteil_los"].append(je_los.mean())
        verlauf["anteil_versorgt"].append(je_versorgt.mean())
        verlauf["anteil_draussen"].append(draussen.mean())
        verlauf["neu_los"].append(int(neu.sum()))
        verlauf["anteil_ohne_vorrat"].append(((vorrat <= 0) & da).mean())   # nur Lebensmittel
        verlauf["anteil_gewarnt"].append((empfangen & da).sum() / anw)
        verlauf["anteil_beachtet"].append((beachtet & da).sum() / anw)
        verlauf["anteil_verstanden"].append((verstanden & da).sum() / anw)
        for j, k in enumerate(KANAELE):
            verlauf[f"empfangen_{k}"].append(((erster_kanal == j) & da).sum() / anw)
        verlauf["anteil_infosuche"].append((((h < info_bis) | info_gang) & da).sum() / anw)
        verlauf["anteil_horten"].append((ist["horten"] & da).sum() / anw)
        verlauf["anteil_verdraengen"].append((ist["verdraengen"] & da).sum() / anw)
        verlauf["anteil_abwarten"].append((ist["abwarten"] & da).sum() / anw)
        verlauf["nachbarn_mittel"].append(float(nb[da].mean()) if da.any() else 0.0)
        verlauf["temperatur_innen_mittel"].append(float(t_innen[da].mean()) if da.any() else np.nan)
        verlauf["anteil_unter_16"].append(((t_innen < sz["warm_schwelle"]) & da).sum() / anw)
        verlauf["anteil_unter_12"].append(((t_innen < sz["kalt_schwelle"]) & da).sum() / anw)
        verlauf["temperatur_aussen"].append(t_aussen)
        verlauf["anteil_netz"].append((hat_netz & da).sum() / anw)
        verlauf["anteil_akku_leer"].append(((akku <= 0) & da).sum() / anw)
        verlauf["anteil_ohne_leitungswasser"].append((~hat_wasser & da).sum() / anw)
        verlauf["anteil_ohne_wasser"].append((ohne_wasser & da).sum() / anw)
        verlauf["akut_neu"].append(int(ereignis.sum()))
        verlauf["je_anlaufstelle"].append(je_anlauf.mean())   # Anteil Nutzer bisher (Personen)
        verlauf["notruf_wartet"].append(int((notruf & akut_schwer & da).sum()))
        verlauf["rettungsdienst_einsaetze"].append(rd_einsaetze)
        if mit_netz:
            # 2c: Zähler der Netz-Mechanismen (kumuliert), damit man sieht, wie viel Hilfe floss
            for k_z, v_z in netz_zaehler.items():
                verlauf.setdefault(f"netz_{k_z}", []).append(v_z)
        if kritis:
            # Paket 2b (Review-Bedingung 3): verpasste Dialysen kumuliert; Spalte nur mit Schalter (V1 unverändert)
            verlauf.setdefault("dialyse_verpasst", []).append(dialyse_verpasst)
            # 2d (4.0): wartende schwere Notrufe nach der Disposition, schwere Fälle ohne Notruf
            verlauf.setdefault("rd_wartend", []).append(int((notruf & akut_schwer).sum()))
            verlauf.setdefault("schwer_ohne_notruf", []).append(int((akut_schwer & ~notruf & da).sum()))
        if modul_b:
            for k_z, v_z in modulb_info.items():
                verlauf.setdefault(f"modulb_{k_z}", []).append(v_z)
            for a_ph in services:
                verlauf.setdefault(f"modulb_phantom_{a_ph}", []).append(modulb_phantom.get(a_ph, 0.0))
        if einsatz or pool_rd or pool_fw:
            for k_z, v_z in kz_2d.items():
                verlauf.setdefault(f"kz2d_{k_z}", []).append(v_z)
            if pool_fw:
                verlauf.setdefault("fw_lt_faktor", []).append(sz.get("_lt_faktor", 1.0))
        belegt = int(((h + 1 < waerme_bis) & da).sum())
        verlauf["waermestube_belegt"].append(belegt)
        verlauf["waermestube_abgewiesen"].append(waerme_abgewiesen)
        verlauf["kritikalitaet_waermestube"].append((belegt + waerme_abgewiesen) / max(sz["waerme_plaetze"], 1))
        verlauf["bargeld_mittel"].append(float(bargeld[da].mean()) if da.any() else 0.0)
        verlauf["akut_offen"].append(int((akut & da).sum()))
        verlauf["medikament_leer"].append(int(med_leer.sum()))
        verlauf["kennt_anlaufstelle"].append((kennt_anlauf & da).sum() / anw)
        verlauf["anteil_luecke_lang"].append(((luecke_dauer >= sz["versorgung_luecke_stunden"]) & da).sum() / anw)
        verlauf["je_luecke_lang"].append(je_luecke_lang.mean())   # kumulativ, alle Agenten
        verlauf["umwelt"].append((umwelt_ind & da).sum() / anw)   # Anteil, der den Reiz kennt
        verlauf["uhrzeit"].append(uhrzeit(sz, h) if uhrzeit(sz, h) is not None else -1)
        verlauf["nacht"].append(int(nacht))
        verlauf["anteil_abgereist"].append(weg.mean())
        verlauf["abreisen"].append(int(abreise_jetzt.sum()))
        anstehend = sum(verlauf[f"nachfrage_{a}"][-1] for a in services)
        bedient_summe = sum(verlauf[f"bedient_{a}"][-1] for a in services)
        verlauf["servicegrad"].append(bedient_summe / anstehend if anstehend > 0 else 1.0)
        offen = (wartet | (vorrat <= 0) | ohne_wasser) & da
        verlauf["versorgungsgrad"].append(1 - offen.sum() / anw)
        # Zweites Maß (seit Nachtrag 10c, Gegencheck): Schutzgrad zählt, was der Versorgungsgrad
        # nicht sieht: offene Akutfälle (inkl. wartender Notrufe), leere Dauermedikation und
        # starke Auskühlung (Kältegrad ≥ 1, d. h. Innentemperatur an/unter der Kälteschwelle).
        kalt_jetzt = (grad >= 1) & da
        ungeschuetzt = ((akut | med_leer) & da) | kalt_jetzt
        verlauf["anteil_kalt"].append(kalt_jetzt.sum() / anw)
        verlauf["bbk_anteil_status_quo"].append(bbk_status_quo)    # nach Daten schon vorgesorgt
        verlauf["bbk_anteil_ist"].append(float(bbk.mean()) if bbk_ziel is not None else bbk_status_quo)
        # Maß des Karten-Threads (Nachtrag 11): Personen in Schlangen an überlasteten Services
        # (K > 1) je Anwesendem; über die Stunden summiert = Wartestunden an überlasteten Orten je Ew.
        verlauf["wartende_ueberlastet"].append(
            sum(verlauf[f"schlange_{a}"][-1] for a in services if verlauf[f"kritikalitaet_{a}"][-1] > 1) / anw)
        verlauf["schutzgrad"].append(1 - ungeschuetzt.sum() / anw)
        if gruppen_ausgabe:
            # Mehrfach-Deprivation nach dem Zählansatz (Alkire & Foster 2011, szenario_design_v2.md 3.2):
            # vier Mängel je Person und Stunde, nur für Anwesende (Abgereiste haben keine Mängel mehr)
            #   1 unversorgt (wartet, ohne Essen oder ohne Wasser) – wie im Versorgungsgrad
            #   2 ausgekühlt (Kältegrad ≥ 1) – wie im Schutzgrad
            #   3 Gesundheit: Medikation leer oder Akutfall offen – wie im Schutzgrad
            #   4 ohne Information: noch keine Warnung empfangen (ANNAHME für 2a; die endgültige
            #     Definition legt die Präregistrierung fest)
            # 2c (Kettenprüfung V2): Kälte-Mangel ab y1_kaelte_grad (2 = unter 8 °C, gegen die
            # Sättigung), Info-Mangel wahlweise "nicht gewarnt UND kennt keine Anlaufstelle"
            kalt_m = (grad >= sz["y1_kaelte_grad"]) & da
            ohne_info = ~empfangen & da
            if sz["y1_info"] == "und_anlauf":
                ohne_info = ohne_info & ~kennt_anlauf
            mangel_o = offen.astype(np.int32) + kalt_m + ((akut | med_leer) & da)   # ohne Info-Mangel
            mangel = mangel_o + ohne_info
            mangel_summe += mangel
            mangel_serie = np.where(mangel >= 2, mangel_serie + 1, 0)
            y1 |= mangel_serie >= sz["versorgung_luecke_stunden"]
            # Sensitivität (vorab festgelegt): Y1 ohne den Info-Mangel
            serie_o = np.where(mangel_o >= 2, serie_o + 1, 0)
            y1_o |= serie_o >= sz["versorgung_luecke_stunden"]
            kalt_stunden += kalt_m
            schwer_stunden += akut_schwer & da
            akut_stunden += akut & da
            g_offen.append(offen.astype(np.int32) @ g_matrix)
            g_unges.append(ungeschuetzt.astype(np.int32) @ g_matrix)
            g_da.append(da.astype(np.int32) @ g_matrix)

        if zustaende:
            z = np.full(n, ZUHAUSE)
            z[je_versorgt] = VERSORGT
            z[(vorrat <= 0) & ~wartet] = OHNE_VORRAT
            z[bedient_jetzt] = UNTERWEGS
            z[wartet] = SCHLANGE
            z[weg] = ABGEREIST
            if raum is None:
                gitter.append(z.reshape(sz["n_seite"], sz["n_seite"]))
            else:
                gitter.append(z)
                ziele.append(np.where(wartet | bedient_jetzt, ziel, -1))
                masten.append(masten_an(p_netz))      # je Funkzelle: Netz an? (Länge M)

    df = pd.DataFrame(verlauf)
    if gruppen_ausgabe:
        return df, gruppen_kennzahlen(g_namen, g_matrix, np.array(g_offen), np.array(g_unges), np.array(g_da),
                                      mangel_summe, y1, akut & da, akut_stunden, y1_o, kalt_stunden,
                                      schwer_stunden)
    if zustaende and raum is not None:
        return df, {"zustand": gitter, "ziel": ziele, "mast_an": masten}
    return (df, gitter) if zustaende else df


# Kippen (seit Nachtrag 9 einheitlich für 05, 09, Karte und Bayes-Netz): Ein Service ist
# MIN_STUNDEN Stunden am Stück überlastet (Kritikalität K > 1). Mit realistischem Notstrom
# sind Supermarkt, Tankstelle und Apotheke in JEDEM Szenario überlastet (zu wenig Kapazität
# im Ausfall, das ist erwartbar und steht im Servicegrad). Der Kipppunkt bezieht sich darum
# auf die Stelle, die die Stadt plant und steuert: die Anlaufstelle (KAT-Leuchtturm).
KIPP_SERVICES = ["anlaufstelle"]
KIPP_MIN_STUNDEN = 3


# ---------------------------------------------------------------------------------------------
# Paket V2 (2b): KRITIS-Daten der Karte (st_augustin/daten/kritis.json, Thread F)
# ---------------------------------------------------------------------------------------------
_KRITIS = {}


def _zelle_xy(ids):
    """x, y (EPSG:3035, linke untere Ecke) aus Gitter-IDs 'CRS3035RES100mN<y>E<x>'."""
    s = pd.Series(ids).astype(str)
    y = s.str.extract(r"mN(\d+)E")[0].astype(float).to_numpy()
    x = s.str.extract(r"E(\d+)$")[0].astype(float).to_numpy()
    return x, y


def morans_i(wert, x, y, schritt=100.0):
    """Moran's I eines Werts je Zelle mit Queen-Nachbarschaft (Zellen im Abstand ≤ 1 Schritt in x und y,
    ohne sich selbst), Gewichte 1. Werte nahe 0 = zufällig, > 0 = räumlich geklumpt."""
    import scipy.sparse as sp
    from scipy.spatial import cKDTree
    pkt = np.column_stack([x / schritt, y / schritt])
    paare = cKDTree(pkt).query_pairs(r=1.5, p=np.inf, output_type="ndarray")
    if len(paare) == 0:
        return float("nan")
    k = len(wert)
    w = sp.coo_matrix((np.ones(2 * len(paare)), (np.r_[paare[:, 0], paare[:, 1]], np.r_[paare[:, 1], paare[:, 0]])),
                      shape=(k, k)).tocsr()
    z = wert - wert.mean()
    nenner = (z ** 2).sum()
    if nenner == 0:
        return float("nan")
    return float(k / w.sum() * (z @ (w @ z)) / nenner)


def modul_b_zuteilen(sz, agenten, replikat, hh, ist_bbk, bbk_r0, seed):
    """Modul B „Herdenschutz durch Vorsorge“: wer sorgt bei Quote α vor?

    - Fest (Arm 1: Haushalte mit G1; Arm 2: Haushalte mit G1–G4) behalten ihren R0-Status bbk_r0
      (bbk_anteil, dieselbe Ziehung wie in R0).
    - Alle übrigen Haushalte bekommen je Seed eine FESTE Reihenfolge aus eigenem Zufallsstrom
      (Seed, 2031). Wer schon nach den Daten vorsorgt (Status quo), steht vorn und zählt mit.
      Danach sorgen Haushalte der Reihe nach vor, bis der Anteil α der Personen erreicht ist.
      Wer bei α vorsorgt, sorgt bei jedem größeren α auch vor (verschachtelt). Liegt α unter dem
      Status quo, bleibt der Status quo (Vorräte aus den Daten lassen sich nicht wegnehmen).
    - Reihenfolge je Verteilung: gleich (zufällig), geklumpt (Logit-Neigung aus Auto, Alter,
      Haushaltsgröße, Eigentum + Zufallseffekt je 100-m-Zelle, plus logistisches Rauschen),
      rand (Haushalte in der 100-m-Zelle eines G1-Haushalts oder einer Nachbarzelle zuerst).
    - Bündel: alles / nur_vorraete (Essen, Wasser, Medikamente) / nur_information (Batterieradio,
      Bargeld, Powerbank) – gilt nur für die variierten Vorsorgenden.
    Rückgabe: bbk, bbk_v, bbk_i, b_var, fest, info (Kennzahlen für die Ausgabe)."""
    if agenten is None or hh is None or "g1" not in agenten:
        raise ValueError("Modul B braucht die synthetische Bevölkerung mit Haushalten und Gruppen (merkmale v2)")
    n = len(agenten)
    H = hh.max() + 1
    rng_b = np.random.default_rng([int(seed or 0), 2031])
    g = {k: agenten[k].to_numpy() == 1 for k in ["g1", "g2", "g3", "g4"]}
    fest_p = g["g1"] if sz["modul_b_arm"] == 1 else (g["g1"] | g["g2"] | g["g3"] | g["g4"])
    fest_h = np.bincount(hh, weights=fest_p, minlength=H) > 0
    fest = fest_h[hh]
    sq_h = np.bincount(hh, weights=ist_bbk, minlength=H) > 0
    groesse = np.bincount(hh, minlength=H).astype(float)
    zelle_id = pd.factorize(agenten["gitter_id"].to_numpy())[0] if "gitter_id" in agenten else np.zeros(n, int)
    zelle_h = np.zeros(H, int); zelle_h[hh] = zelle_id
    vert = sz["modul_b_verteilung"]
    u_h = rng_b.random(H)                                     # wird in jeder Verteilung gezogen
    gw = sz["modul_b_gewichte"]
    eigentum_da = "eigentuemer" in agenten
    if vert == "gleich":
        schluessel = u_h
    elif vert == "geklumpt":
        auto_h = np.bincount(hh, weights=agenten["auto"].to_numpy(), minlength=H) / groesse
        alter_h = np.bincount(hh, weights=agenten["alter"].to_numpy(), minlength=H) / groesse
        eig_h = (np.bincount(hh, weights=agenten["eigentuemer"].to_numpy(), minlength=H) / groesse
                 if eigentum_da else np.zeros(H))
        # Zufallseffekt je 100-m-Zelle, räumlich geglättet (Mittel über die Zelle und ihre
        # Queen-Nachbarn, danach wieder auf zelle_sd skaliert): Nachbarviertel ähneln sich
        # (Wohnsegregation), sonst wäre Moran's I ≈ 0 trotz Klumpung innerhalb der Zellen
        z_roh = rng_b.normal(0, 1, zelle_id.max() + 1)
        xg, yg = _zelle_xy(pd.Series(agenten["gitter_id"].to_numpy()).groupby(zelle_id).first().to_numpy())
        from scipy.spatial import cKDTree
        baum_z = cKDTree(np.column_stack([xg, yg]) / 100.0)
        nb_z = baum_z.query_ball_point(np.column_stack([xg, yg]) / 100.0, r=1.5, p=np.inf)
        z_gl = np.array([z_roh[j].mean() for j in nb_z])
        z_eff = gw["zelle_sd"] * (z_gl - z_gl.mean()) / max(z_gl.std(), 1e-9)
        logit = (gw["auto"] * auto_h + gw["alter_10j"] * (alter_h - 50) / 10
                 + gw["hh_groesse"] * (groesse - 2) + gw["eigentuemer"] * eig_h + z_eff[zelle_h])
        schluessel = logit + np.log(u_h / (1 - u_h + 1e-12) + 1e-12)   # + logistisches Rauschen
    elif vert == "rand":
        x, y = _zelle_xy(agenten["gitter_id"].to_numpy())
        xz = np.zeros(zelle_id.max() + 1); yz = np.zeros(zelle_id.max() + 1)
        xz[zelle_id] = x; yz[zelle_id] = y
        from scipy.spatial import cKDTree
        g1_zellen = np.unique(zelle_id[g["g1"]])
        baum = cKDTree(np.column_stack([xz[g1_zellen], yz[g1_zellen]]) / 100.0)
        d, _ = baum.query(np.column_stack([xz, yz]) / 100.0, p=np.inf)
        nah_z = d <= 1.0                                       # eigene oder Nachbarzelle
        schluessel = nah_z[zelle_h] * 1.0 + u_h                # nahe zuerst, darin zufällig
    else:
        raise ValueError(f"modul_b_verteilung unbekannt: {vert}")
    # Reihenfolge der variierbaren Haushalte: Status quo vorn, dann nach Schlüssel absteigend
    frei_h = ~fest_h & (groesse > 0)
    idx = np.flatnonzero(frei_h)
    idx = idx[np.lexsort((-schluessel[idx], ~sq_h[idx]))]
    kum_vor = np.cumsum(groesse[idx]) - groesse[idx]
    ziel = sz["modul_b_alpha"] * groesse[idx].sum()
    waehlt_h = np.zeros(H, bool)
    waehlt_h[idx[kum_vor < ziel - 1e-9]] = True
    waehlt_h |= sq_h & frei_h
    var = waehlt_h[hh] & ~fest
    bbk = np.where(fest, bbk_r0, var)
    b = sz["modul_b_buendel"]
    bbk_v = np.where(fest, bbk_r0, var & (b != "nur_information")) | ist_bbk
    bbk_i = np.where(fest, bbk_r0, var & (b != "nur_vorraete")) | ist_bbk
    b_var = bbk & ~fest
    # Moran's I der Vorsorge unter den Variierten je 100-m-Zelle
    moran = float("nan")
    if "gitter_id" in agenten:
        frei_p = ~fest
        k_z = np.bincount(zelle_id, weights=frei_p, minlength=zelle_id.max() + 1)
        v_z = np.bincount(zelle_id, weights=var, minlength=zelle_id.max() + 1)
        ok = k_z > 0
        x, y = _zelle_xy(pd.Series(agenten["gitter_id"].to_numpy()).groupby(zelle_id).first().to_numpy())
        if ok.sum() > 2:
            moran = morans_i(v_z[ok] / k_z[ok], x[ok], y[ok])
    info = {"alpha": float(sz["modul_b_alpha"]), "anteil_var": float(var[~fest].mean()) if (~fest).any() else 0.0,
            "anteil_fest": float(bbk[fest].mean()) if fest.any() else 0.0, "n_fest": int(fest.sum()),
            "status_quo_var": float(ist_bbk[~fest].mean()) if (~fest).any() else 0.0,
            "moran_i": moran, "eigentum_fehlt": float(not eigentum_da)}
    return bbk, bbk_v, bbk_i, b_var, fest, info


def kritis_laden():
    """Orte aus kritis.json (zwischengespeichert)."""
    if "d" not in _KRITIS:
        _KRITIS["d"] = json.loads((ORDNER / "st_augustin" / "daten" / "kritis.json").read_text(encoding="utf-8"))
    return _KRITIS["d"]


def _km_mitte(km_id):
    """Mittelpunkt (x, y in EPSG:3035) einer 1-km-Zelle aus ihrer ID 'CRS3035RES1000mN<y>E<x>'."""
    n_teil, e_teil = km_id.split("mN")[1].split("E")
    return float(e_teil) + 500.0, float(n_teil) + 500.0


def netz_vorbereiten(netz, agenten):
    """Matrizen für die Netz-Mechanismen (Paket 2b), aus raum["netz"] der Bevölkerung.
    Alle H × H (Haushalte), CSR. Gewichte: Haus 1,0, Nachbarn 0,5, Familie 1,0, Bekannte 0,5."""
    import scipy.sparse as sp

    def binaer(a):
        a = a.copy().tocsr()
        a.data[:] = 1
        return a

    def nah(a, abstand, grenze=1000.0):
        # Kanten von F bzw. B, die zu Fuß erreichbar sind (≤ 1 km; Annahme der Bevölkerung)
        a = a.copy().tocsr()
        a.data = np.where(abstand.tocsr().data <= grenze, a.data, 0)
        a.eliminate_zeros()
        return a

    N, F, B = netz["N"].tocsr(), netz["F"].tocsr(), netz["B"].tocsr()
    F_nah, B_nah = nah(F, netz["abstand_F"]), nah(B, netz["abstand_B"])
    hh = netz["hh"]
    H = len(netz["isoliert"])
    m = {"hh": hh, "H": H,
         "sozial": (N + F + B).tocsr(),                  # Hinweisreiz: wer sieht/hört, dass andere losgehen
         "sozial01": binaer(N + F + B),
         "haus": netz["N_haus"].tocsr(),                  # gewichtet (isolierte Haushalte × n_isoliert)
         "persoenlich": (N + F_nah + B_nah).tocsr(),     # Mundpropaganda ohne Telefon
         "fern": ((F - F_nah) + (B - B_nah)).tocsr(),     # nur per Telefon/Nachricht
         "hilfe01": binaer(N + F),                        # wer hilft: Nachbarn, Haus, Familie in der Stadt
         # gewichtet (Haus/Familie 1,0, Nachbarn 0,5; isolierte Haushalte mit n_isoliert < 1 schwächer)
         "hilfe": (N + F).tocsr(),
         "D": binaer(netz["D"]), "P": binaer(netz["P"]),
         "groesse": np.bincount(hh, minlength=H).astype(float),
         "verwandte_ausserhalb": np.asarray(netz["verwandte_ausserhalb"], bool)}
    for k in ("fern",):
        m[k].eliminate_zeros()
    return m


def _hh_maske(m, x):
    """True je Haushalt, wenn mindestens eine Person x erfüllt."""
    return np.bincount(m["hh"], weights=x.astype(float), minlength=m["H"]) > 0


def _netz_anteil(a, x_h):
    """Gewichteter Anteil der Kontakte (Zeilen von a), deren Haushalt x_h erfüllt; 0 ohne Kontakte."""
    z = a @ x_h.astype(float)
    nn = np.asarray(a.sum(1)).ravel()
    return np.divide(z, nn, out=np.zeros_like(z), where=nn > 0)


def klinik_fahrzeit(agenten, sz):
    """Fahrzeit (Minuten) je Agent zur zuständigen Klinik (KRITIS G1).
    Erwachsene: nächste Notaufnahme außerhalb (fahrzeit_min_je_km_id der Karte, Minimum über die
    Randknoten). Kinder unter 18: Asklepios Kinderklinik in der Stadt; Fahrzeit mit denselben
    Annahmen wie die Karte (Luftlinie × Umwegfaktor, Geschwindigkeit, Zuschlag)."""
    d = kritis_laden()
    orte, ann = d["orte"], d["annahmen"]
    rand = [o for o in orte if o["typ"] == "klinik" and o.get("notaufnahme")]
    km = agenten["km_id"].to_numpy()
    zellen = pd.unique(km)
    erw = {z: min(o["fahrzeit_min_je_km_id"].get(z, o["fahrzeit_min"]) for o in rand) for z in zellen}
    fz = np.array([erw[z] for z in km], float)
    kk = [o for o in orte if o["typ"] == "kinderklinik"]
    if kk and sz["kinderklinik_nur_kinder"]:
        kx, ky = kk[0]["x"], kk[0]["y"]
        kind = {}
        for z in zellen:
            x, y = _km_mitte(z)
            km_weg = np.hypot(x - kx, y - ky) / 1000 * ann["umwegfaktor"]["wert"]
            kind[z] = km_weg / ann["geschwindigkeit_kmh"]["wert"] * 60 + ann["zuschlag_min"]["wert"]
        ist_kind = agenten["alter"].to_numpy() < 18
        fz = np.where(ist_kind, np.array([kind[z] for z in km]), fz)
    return fz


# ---------------------------------------------------------------------------------------------
# Paket V2 (2a): Gruppen und Maße je Gruppe
# ---------------------------------------------------------------------------------------------
# Gruppen vorab aus der Literatur (report/szenario_design_v2.md 1.4; Präregistrierung):
#   G1 alleinlebend ab 75 in Privathaushalten (Hauptgruppe; Entscheidung Marvin 18.12.2026:
#      ohne Gemeinschaftsunterkunft, hh_typ 0)
#   G2 Pflegebedarf (neue Spalte pflegebedarf der Bevölkerung; fehlt sie, bleibt G2 leer)
#   G3 ohne Auto
#   G4 Haushalt mit Kind unter 6
#   Mitte = in keiner der vier Gruppen. Gruppen überschneiden sich (z. B. G1 ∩ G3).
# Übergangslösung, bis die Bevölkerung eine Funktion gruppen() liefert; dann wird diese genutzt.
GRUPPEN = ["stadt", "G1", "G2", "G3", "G4", "mitte"]


def gruppen_bilden(agenten, replikat=None):
    """{Gruppe: bool-Array je Agent} für G1–G4 und Mitte.

    Reihenfolge der Quellen:
      1. Spalten g1 … g4 in den Agenten (Bevölkerung mit merkmale="v2" lädt sie mit)
      2. bevoelkerung.lade_gruppen(replikat): Gruppen aus der V2-Datei, passend zu einem V1-Lauf
         (Zeile i ist in V1 und V2 dieselbe Person) – so bekommen V1-Läufe ihre Gruppen
      3. Ersatz aus den Agentenspalten (G2 bleibt leer, weil es pflegebedarf in V1 nicht gibt)"""
    if all(c in agenten for c in ["g1", "g2", "g3", "g4"]):
        g = {k.upper(): agenten[k].to_numpy() == 1 for k in ["g1", "g2", "g3", "g4"]}
    elif replikat is not None and (replikat, "gruppen") in BEVOELKERUNG["cache"]:
        tab = BEVOELKERUNG["cache"][(replikat, "gruppen")]
        g = {k.upper(): tab[k].to_numpy() == 1 for k in ["g1", "g2", "g3", "g4"]}
    else:
        hh = agenten["haushalt_id"].to_numpy()
        groesse = pd.Series(hh).map(pd.Series(hh).value_counts()).to_numpy()
        alter = agenten["alter"].to_numpy()
        privat = agenten["hh_typ"].to_numpy() != 0 if "hh_typ" in agenten else np.ones(len(hh), bool)
        kind_u6 = pd.Series(alter < 6).groupby(hh).transform("any").to_numpy()
        g = {"G1": (groesse == 1) & (alter >= 75) & privat,
             "G2": (agenten["pflegebedarf"].to_numpy() == 1) if "pflegebedarf" in agenten
             else np.zeros(len(hh), bool),
             "G3": agenten["auto"].to_numpy() == 0,
             "G4": kind_u6}
    g["mitte"] = ~(g["G1"] | g["G2"] | g["G3"] | g["G4"])
    return g


def gruppen_matrix(agenten, n, bbk, replikat=None):
    """Namen und 0/1-Matrix n × Spalten: je Gruppe einmal alle, einmal nur ohne BBK-Vorsorge
    (Design 5b: indirekter Schutz für die, die selbst NICHT vorsorgen). Im Gittermodus
    (keine Haushalte) nur die Stadt."""
    gruppen = {"stadt": np.ones(n, bool)}
    if agenten is not None and "haushalt_id" in agenten:
        gruppen.update(gruppen_bilden(agenten, replikat))
    namen, spalten = [], []
    for k, m in gruppen.items():
        namen += [(k, "alle"), (k, "ohne_bbk")]
        spalten += [m, m & ~bbk]
    return namen, np.column_stack(spalten).astype(np.int32)


def gruppen_kennzahlen(namen, g_matrix, g_offen, g_unges, g_da, mangel_summe, y1, akut_ende, akut_stunden,
                       y1_ohne_info=None, kalt_stunden=None, schwer_stunden=None):
    """Eine Zeile je (Gruppe, Teil) mit den Maßen Y1–Y5 und der Verteilung der Belastung.

    Y1  Anteil der Gruppe mit ≥ 12 h am Stück mit mindestens 2 Mängeln gleichzeitig (primär)
    Y2  Deprivations-Personenstunden je Person: Summe über Stunden der Zahl gleichzeitiger Mängel
    Y3  Versorgungsverlust in Stunden: Σ_h Anteil Unversorgter unter den anwesenden Gruppenmitgliedern
        (gleiche Formel wie der V1-Versorgungsverlust, nur je Gruppe)
    Y4  Schutzverlust in Stunden (dito mit „ungeschützt“)
    Y5  offene Akutfälle am Ende je 1.000 (Y5a) und Stunden mit offenem Akutfall je 1.000 (Y5b);
        vorläufig, bis die Gesundheitsversorgung in V2 gebaut ist
    Verteilung von Y2 je Person: p50, p90, p99, CVaR10 (Mittel der schwersten 10 %) und
    Atkinson-Index mit ε = 1 (1 − geometrisches Mittel / Mittel; auf Y2 + 1, weil der
    Index Nullen nicht verträgt)."""
    zeilen = []
    anw = np.maximum(g_da, 1)
    for j, (gruppe, teil) in enumerate(namen):
        m = g_matrix[:, j].astype(bool)
        k = int(m.sum())
        z = {"gruppe": gruppe, "teil": teil, "n": k}
        if k == 0:
            zeilen.append(z)
            continue
        last = mangel_summe[m].astype(float)
        sortiert = np.sort(last)
        x1 = last + 1
        if y1_ohne_info is not None:
            z["Y1_ohne_info"] = float(y1_ohne_info[m].mean())       # 2c: Sensitivität ohne Info-Mangel
            z["kaeltestunden"] = float(kalt_stunden[m].mean())      # 2c: Stunden mit Kälte-Mangel je Person
        if schwer_stunden is not None:
            z["Y5c"] = float(schwer_stunden[m].sum() / k * 1000)    # 2d: Stunden mit schwerem Notfall je 1.000
        z.update({"Y1": float(y1[m].mean()), "Y2": float(last.mean()),
                  "Y3": float((g_offen[:, j] / anw[:, j]).sum()), "Y4": float((g_unges[:, j] / anw[:, j]).sum()),
                  "Y5a": float(akut_ende[m].sum() / k * 1000), "Y5b": float(akut_stunden[m].sum() / k * 1000),
                  "Y2_p50": float(np.quantile(last, 0.5)), "Y2_p90": float(np.quantile(last, 0.9)),
                  "Y2_p99": float(np.quantile(last, 0.99)),
                  "Y2_cvar10": float(sortiert[-max(1, int(np.ceil(0.1 * k))):].mean()),
                  "Y2_atkinson1": float(1 - np.exp(np.log(x1).mean()) / x1.mean())})
        zeilen.append(z)
    return pd.DataFrame(zeilen)


def laengste_serie(maske):
    """Längste Folge von True-Werten (z. B. Stunden am Stück mit K > 1)."""
    beste = lauf = 0
    for wert in maske:
        lauf = lauf + 1 if wert else 0
        beste = max(beste, lauf)
    return beste


def kipp_stunde(df, services=None, min_stunden=None):
    """Erste Stunde, in der eine Serie von min_stunden Stunden mit K > 1 an einem der
    services beginnt; None, wenn das System nicht kippt."""
    services = KIPP_SERVICES if services is None else services
    min_stunden = KIPP_MIN_STUNDEN if min_stunden is None else min_stunden
    beginn = []
    for a in services:
        lauf = 0
        for i, k in enumerate(df[f"kritikalitaet_{a}"].to_numpy()):
            lauf = lauf + 1 if k > 1 else 0
            if lauf == min_stunden:
                beginn.append(int(df["stunde"].iloc[i]) - min_stunden + 1)
                break
    return min(beginn) if beginn else None


def gekippt(df, services=None, min_stunden=None):
    """True, wenn das System im Lauf df kippt (siehe kipp_stunde)."""
    return kipp_stunde(df, services, min_stunden) is not None


# =============================================================================================
# Synthetische Bevölkerung von Sankt Augustin (seit Nachtrag 11)
# =============================================================================================
# Ist der Modus an (Umgebungsvariable ABM_BEVOELKERUNG=1 oder bevoelkerung_aktivieren()),
# rechnet simuliere() OHNE eigene raum/agenten-Angabe nicht mehr auf dem 50×50-Gitter, sondern
# mit allen 56.060 synthetischen Einwohnern (bevoelkerung/, IPU aus Zensus 2022 + Mikrozensus).
#   * Lauf mit Seed s nutzt Replikat (s mod R) + 1. So steckt die Unsicherheit der Synthese
#     (welche Haushalte wohin) als zusätzliche Streuquelle in jeder Monte-Carlo-Verteilung.
#   * einwohner_faktor = Einwohner / 2.500 (alle "je 2.500 Ew."-Werte wachsen mit).
#   * Fallback: Fehlen die Campus-File-Replikate (gitignored, Lizenz), nimmt das Modell den
#     Ersatz-Seed; fehlt auch der, das Gitter (mit Warnung).
#   * Läufe mit zustaende=True (Gitter-Bilder) bleiben auf dem Gitter.
BEVOELKERUNG = {"aktiv": os.environ.get("ABM_BEVOELKERUNG", "0") == "1",
                "replikate": int(os.environ.get("ABM_REPLIKATE", "20")),
                "k": 8, "cache": {}, "quelle": None, "prozesse": int(os.environ.get("ABM_PROZESSE", "8")),
                # Paket V2: Schalter der Bevölkerung (bevoelkerung.lade_fuer_abm), Standard = v1.0.
                #   merkmale     "v1" | "v2"   (v2: pflegebedarf, pflege-Fix, abhängige Merkmale, Gruppen)
                #   koordinaten  "v1" | "zelle" (zelle: korrigiert die %.4g-Rundung → echte Nachbarn)
                #   mast_quelle  "schematisch" (38) | "emf_1km" (22, öffentlich) | "emf_punkte" (intern)
                # Für V2-Hauptläufe: merkmale="v2", koordinaten="zelle", mast_quelle="emf_1km".
                "lader": {"merkmale": "v1", "koordinaten": "v1", "mast_quelle": "schematisch", "netz": False,
                           "n_isoliert": 1.0, "n_alter": "flach"}}
LADER_V1 = dict(BEVOELKERUNG["lader"])


def bevoelkerung_aktivieren(aktiv=True, replikate=None, **lader):
    """Bevölkerungsmodus an/aus. lader: Schalter der Bevölkerung (siehe BEVOELKERUNG["lader"]),
    z. B. bevoelkerung_aktivieren(mast_quelle="emf_1km"). Andere Schalter → anderer Cache-Eintrag."""
    BEVOELKERUNG["aktiv"] = aktiv
    if replikate:
        BEVOELKERUNG["replikate"] = replikate
    for k, v in lader.items():
        if k not in BEVOELKERUNG["lader"]:
            raise KeyError(f"unbekannter Bevölkerungs-Schalter {k}")
        BEVOELKERUNG["lader"][k] = v


def _lader_schluessel():
    """Nur die vom V1-Standard abweichenden Schalter (leer = V1). Teil des Cache-Schlüssels."""
    return tuple(sorted((k, v) for k, v in BEVOELKERUNG["lader"].items() if LADER_V1[k] != v))


def bevoelkerung_laden(replikat):
    """(agenten, raum) eines Replikats, zwischengespeichert. None, wenn nichts da ist."""
    c = BEVOELKERUNG["cache"]
    schluessel = (replikat, _lader_schluessel()) if _lader_schluessel() else replikat
    if schluessel in c:
        return c[schluessel]
    if str(ORDNER / "bevoelkerung") not in sys.path:
        sys.path.insert(0, str(ORDNER / "bevoelkerung"))
    from bevoelkerung import lade_fuer_abm
    for quelle in ("standard", "ersatz"):
        try:
            # Abweichende Schalter nur übergeben, wenn gesetzt (V1-Aufruf bleibt wörtlich gleich)
            c[schluessel] = lade_fuer_abm(replikat=replikat, k=BEVOELKERUNG["k"], seed=quelle,
                                          **dict(_lader_schluessel()))
            if BEVOELKERUNG["quelle"] not in (None, quelle):
                warnings.warn("Replikate aus verschiedenen Seeds gemischt")
            BEVOELKERUNG["quelle"] = quelle
            return c[schluessel]
        except FileNotFoundError:
            continue
    warnings.warn("Keine synthetische Bevölkerung gefunden – rechne auf dem Gitter.")
    c[schluessel] = None
    return None


def _bev_pfad():
    """bevoelkerung/ vorn in den Suchpfad, damit `import bevoelkerung` das Modul bevoelkerung.py findet
    (sonst würde der gleichnamige Ordner als leeres Namensraum-Paket importiert)."""
    if str(ORDNER / "bevoelkerung") not in sys.path:
        sys.path.insert(0, str(ORDNER / "bevoelkerung"))


def gruppen_laden(replikat):
    """Gruppen G1–G4 eines Replikats aus der V2-Datei der Bevölkerung (für V1-Läufe, deren Agenten
    keine Gruppenspalten haben), zwischengespeichert. Fehlt die Funktion oder Datei: nichts tun."""
    c = BEVOELKERUNG["cache"]
    if (replikat, "gruppen") in c:
        return
    try:
        _bev_pfad()
        from bevoelkerung import lade_gruppen
        c[(replikat, "gruppen")] = lade_gruppen(replikat, BEVOELKERUNG["quelle"] or "standard")
    except (ImportError, FileNotFoundError, KeyError):
        pass


def bevoelkerung_beschreibung():
    """Kurztext für Grafik-Fußnoten."""
    if not BEVOELKERUNG["aktiv"]:
        return "50×50-Gitter (2.500 Agenten)"
    if BEVOELKERUNG["quelle"] is None:
        bevoelkerung_laden(1)
    q = {"standard": "Seed Mikrozensus-Campus-File", "ersatz": "Ersatz-Seed"}.get(BEVOELKERUNG["quelle"], "?")
    return f"synthetische Bevölkerung Sankt Augustin (56.060 Agenten, {BEVOELKERUNG['replikate']} Replikate, {q})"


def kennzahlen_eines_laufs(x):
    """Hauptmaße eines einzelnen Laufs (Stundentabelle x) als dict."""
    kh = kipp_stunde(x)
    return {"versorgungsverlust_h": float((1 - x.versorgungsgrad).sum()),
            "servicegradverlust_h": float((1 - x.servicegrad).sum()),
            "schutzverlust_h": float((1 - x.schutzgrad).sum()),
            "anteil_luecke_lang": float(x.je_luecke_lang.iloc[-1]),
            "wartestunden_ueberlastet_je_ew": float(x.wartende_ueberlastet.sum()),
            "abgereist_72h": float(x.anteil_abgereist.iloc[-1]),
            "gewarnt_24h": float(x.loc[x.stunde == 24, "anteil_gewarnt"].mean()),
            "kmax_anlaufstelle": float(x.kritikalitaet_anlaufstelle.max()),
            "kipp_stunde": np.nan if kh is None else kh,
            # nur mit kritis_gesundheit vorhanden (sonst fehlt die Spalte, V1-Format bleibt)
            **({"dialyse_verpasst": float(x.dialyse_verpasst.iloc[-1])} if "dialyse_verpasst" in x else {}),
            # 2c: Netz-Zähler (Summe über 72 h), nur mit netz_v2
            **{c: float(x[c].iloc[-1]) for c in x.columns if c.startswith("netz_")},
            # 2d: Einsatzkräfte (nur mit den Schaltern); Wartezeit RTW im Mittel
            **{c[5:]: float(x[c].iloc[-1]) for c in x.columns if c.startswith("kz2d_")},
            **{c: float(x[c].iloc[-1]) for c in x.columns if c.startswith("modulb_")},
            **({"rd_wartezeit_mittel_h": float(x.kz2d_rd_wartestunden.iloc[-1] / max(x.kz2d_rd_einsaetze.iloc[-1], 1))}
               if "kz2d_rd_einsaetze" in x else {}),
            **({"rd_wartend_max": float(x.rd_wartend.max())} if "rd_wartend" in x else {})}


def lauf_kennzahlen(mc, **merkmale):
    """Eine Zeile je Lauf mit den Hauptmaßen (für gepaarte Auswertungen; Seed = seed_basis + lauf)."""
    zeilen = []
    for lauf, x in mc.groupby("lauf"):
        z = kennzahlen_eines_laufs(x)
        z.pop("kmax_anlaufstelle")           # Spalten wie in Nachtrag 11b (CSV-Format unverändert)
        zeilen.append({**merkmale, "lauf": lauf, **z})
    return pd.DataFrame(zeilen)


# ---------------------------------------------------------------------------------------------
# Paket V2 (2a): Rechenplan mit Ergebnis-Cache (P2), einem Pool (P3) und nur Kennzahlen (P4)
# ---------------------------------------------------------------------------------------------
# plan_rechnen(param, personen, aufgaben) rechnet eine ganze Liste von Läufen
# (z. B. alle 5.760 Läufe von Design A) in EINEM Pool. Jeder Arbeiter gibt nur zurück:
#   - eine Zeile Kennzahlen (kennzahlen_eines_laufs) und
#   - die Gruppentabelle (Y1–Y5 je Gruppe, gruppen_kennzahlen),
#   - die volle Stundentabelle nur, wenn die Aufgabe verlauf=True hat (für Grafiken).
# Jedes Ergebnis landet zusätzlich im Cache ergebnisse/cache/<Schlüssel>.pkl. Der Schlüssel ist ein
# SHA-256 über ALLES, was das Ergebnis bestimmt: Quelltext von abm.py, bevoelkerung.py und masten.py,
# param, personen, das vollständig zusammengebaute Szenario, Seed, Bevölkerungs-Schalter, Zahl der
# Replikate und die Bytes der Bevölkerungsdatei des Replikats. Ändert sich eins davon, wird neu
# gerechnet; ein veralteter Eintrag wird nie gelesen. CACHE["aus"] = True (oder ABM_OHNE_CACHE=1)
# erzwingt Neurechnen.
CACHE = {"ordner": ORDNER / "ergebnisse" / "cache", "aus": os.environ.get("ABM_OHNE_CACHE", "0") == "1",
         "treffer": 0, "gerechnet": 0}
_POOL = {"pool": None, "zustand": None}


def _hash_bytes(*teile):
    import hashlib
    h = hashlib.sha256()
    for t in teile:
        h.update(t if isinstance(t, bytes) else str(t).encode())
        h.update(b"|")
    return h.hexdigest()


_DATEI_HASH = {}


def _datei_hash(pfad):
    pfad = Path(pfad)
    if not pfad.exists():
        return "fehlt"
    k = (str(pfad), pfad.stat().st_mtime_ns, pfad.stat().st_size)
    if k not in _DATEI_HASH:
        _DATEI_HASH[k] = _hash_bytes(pfad.read_bytes())
    return _DATEI_HASH[k]


def _bevoelkerungsdatei(replikat):
    """Pfad der Agentendatei eines Replikats (für den Cache-Schlüssel), sonst None."""
    try:
        _bev_pfad()
        from bevoelkerung import _datei
        return _datei(replikat, BEVOELKERUNG["quelle"] or "standard", BEVOELKERUNG["lader"]["merkmale"])
    except Exception:
        return None


def cache_schluessel(param, personen, szenario, seed):
    """Eindeutiger Schlüssel eines Laufs (siehe Kommentar oben)."""
    quellen = [ORDNER / "abm.py", ORDNER / "bevoelkerung" / "bevoelkerung.py", ORDNER / "bevoelkerung" / "masten.py"]
    sz = szenario_zusammenbauen(szenario)
    teile = [_datei_hash(q) for q in quellen]
    teile += [json.dumps(param, sort_keys=True, default=str),
              pd.util.hash_pandas_object(personen, index=True).sum() if personen is not None else "-",
              json.dumps(sz, sort_keys=True, default=str), int(seed)]
    if BEVOELKERUNG["aktiv"]:
        r = int(seed) % BEVOELKERUNG["replikate"] + 1
        datei = _bevoelkerungsdatei(r)
        teile += ["bev", BEVOELKERUNG["replikate"], _lader_schluessel(), r,
                  _datei_hash(datei) if datei is not None else "keine"]
    return _hash_bytes(*teile)[:32]


def _plan_lauf(args):
    """Arbeiter: ein Lauf → (Index, Ergebnis-dict). Läuft im Pool oder direkt."""
    i, param, personen, aufgabe, schluessel = args
    df, gruppen_df = simuliere(param, personen, aufgabe.get("szenario"), seed=aufgabe["seed"],
                               gruppen_ausgabe=True)
    erg = {"kennzahlen": kennzahlen_eines_laufs(df), "gruppen": gruppen_df,
           "verlauf": df if aufgabe.get("verlauf") else None}
    if schluessel is not None:
        import pickle
        CACHE["ordner"].mkdir(parents=True, exist_ok=True)
        pfad = CACHE["ordner"] / f"{schluessel}.pkl"
        tmp = pfad.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_bytes(pickle.dumps(erg))
        tmp.replace(pfad)                    # erst fertig schreiben, dann umbenennen
    return i, erg


def _pool_holen(seeds):
    """Einen Pool für den ganzen Plan (P3). Fork-Prozesse sehen den Speicher des Hauptprozesses
    zum Zeitpunkt des Starts: Darum werden die Replikate VORHER geladen, und der Pool wird neu
    gestartet, wenn sich die Bevölkerungs-Schalter geändert haben."""
    import multiprocessing as mp
    zustand = (BEVOELKERUNG["replikate"], _lader_schluessel(), BEVOELKERUNG["prozesse"])
    for r in sorted({int(x) % BEVOELKERUNG["replikate"] + 1 for x in seeds}):
        bevoelkerung_laden(r)
        gruppen_laden(r)
    geladen = {k for k in BEVOELKERUNG["cache"]}
    if _POOL["pool"] is not None and _POOL["zustand"] == (zustand, geladen):
        return _POOL["pool"]
    pool_schliessen()
    _POOL["pool"] = mp.get_context("fork").Pool(BEVOELKERUNG["prozesse"])
    _POOL["zustand"] = (zustand, geladen)
    return _POOL["pool"]


def pool_schliessen():
    if _POOL["pool"] is not None:
        _POOL["pool"].close()
        _POOL["pool"].join()
        _POOL["pool"] = None


import atexit  # noqa: E402
atexit.register(pool_schliessen)


def plan_rechnen(param, personen, aufgaben, fortschritt=True):
    """Rechnet alle Aufgaben; gibt (kennzahlen_df, gruppen_df, verlaeufe) zurück.

    aufgaben: Liste von dicts mit "seed" (Pflicht), "szenario" (Overrides wie bei simuliere),
              beliebigen Merkmalen (z. B. "zelle", "lauf", "K", "W" …), die als Spalten in die
              Ergebnisse übernommen werden, und optional "verlauf": True.
    Ergebnisse: kennzahlen_df – eine Zeile je Aufgabe; gruppen_df – je Aufgabe × Gruppe × Teil;
                verlaeufe – {Index: Stundentabelle} nur für Aufgaben mit verlauf=True.
    Reihenfolge der Ausgabe = Reihenfolge der Aufgaben (unabhängig davon, wer zuerst fertig ist)."""
    import pickle
    t0 = time.time()
    ergebnisse, offen = {}, []
    for i, a in enumerate(aufgaben):
        schluessel = None if CACHE["aus"] else cache_schluessel(param, personen, a.get("szenario"), a["seed"])
        pfad = CACHE["ordner"] / f"{schluessel}.pkl" if schluessel else None
        if pfad is not None and pfad.exists():
            erg = pickle.loads(pfad.read_bytes())
            if a.get("verlauf") and erg["verlauf"] is None:
                offen.append((i, param, personen, a, schluessel))     # Verlauf fehlt im Cache
                continue
            ergebnisse[i] = erg
            CACHE["treffer"] += 1
        else:
            offen.append((i, param, personen, a, schluessel))
    if offen:
        parallel_moeglich = BEVOELKERUNG["aktiv"] and BEVOELKERUNG["prozesse"] > 1 and len(offen) > 1
        if parallel_moeglich:
            pool = _pool_holen([o[3]["seed"] for o in offen])
            for k, (i, erg) in enumerate(pool.imap_unordered(_plan_lauf, offen, chunksize=1), 1):
                ergebnisse[i] = erg
                if fortschritt and (k % 50 == 0 or k == len(offen)):
                    print(f"  {k}/{len(offen)} Läufe ({time.time() - t0:.0f} s)", flush=True)
        else:
            for o in offen:
                i, erg = _plan_lauf(o)
                ergebnisse[i] = erg
        CACHE["gerechnet"] += len(offen)
    merkmale = [{k: v for k, v in a.items() if k not in ("szenario", "verlauf")} for a in aufgaben]
    kz = pd.DataFrame([{**merkmale[i], **ergebnisse[i]["kennzahlen"]} for i in range(len(aufgaben))])
    gr = pd.concat([ergebnisse[i]["gruppen"].assign(**merkmale[i]) for i in range(len(aufgaben))],
                   ignore_index=True)
    vl = {i: ergebnisse[i]["verlauf"] for i in range(len(aufgaben)) if ergebnisse[i]["verlauf"] is not None}
    if fortschritt:
        print(f"plan_rechnen: {len(aufgaben)} Läufe, davon {len(aufgaben) - len(offen)} aus dem Cache, "
              f"{time.time() - t0:.0f} s", flush=True)
    return kz, gr, vl


def _lauf(args):
    param, personen, szenario, s, i = args
    return simuliere(param, personen, szenario, seed=s).assign(lauf=i)


def monte_carlo(param, personen, szenario=None, laeufe=20, seed=0):
    """Viele Läufe, weil jeder Lauf zufällig ist. Gibt alle Läufe untereinander zurück.
    Im Bevölkerungsmodus parallel (fork, die Replikate werden vorher geladen und geteilt)."""
    aufgaben = [(param, personen, szenario, seed + i, i) for i in range(laeufe)]
    return pd.concat(parallel(_lauf, aufgaben, [seed + i for i in range(laeufe)]), ignore_index=True)


def parallel(funktion, aufgaben, seeds=()):
    """Führt funktion(a) für alle Aufgaben aus; im Bevölkerungsmodus auf mehreren Kernen.
    seeds: die Seeds, deren Replikate vorab geladen werden (damit sie alle Prozesse teilen)."""
    if not BEVOELKERUNG["aktiv"] or BEVOELKERUNG["prozesse"] <= 1 or len(aufgaben) < 2:
        return [funktion(a) for a in aufgaben]
    for s in set(int(x) % BEVOELKERUNG["replikate"] + 1 for x in seeds) or {1}:
        bevoelkerung_laden(s)
    import multiprocessing as mp
    with mp.get_context("fork").Pool(min(BEVOELKERUNG["prozesse"], len(aufgaben))) as pool:
        return pool.map(funktion, aufgaben, chunksize=1)
