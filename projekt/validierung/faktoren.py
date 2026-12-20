"""Die gesetzten Annahmen für die Sensitivitätsanalyse (präregistriert in report/validierung.md).

ALLE Werte sind gesetzte Annahmen aus daten/szenario.json (Block abm_annahmen u. a.), keine
Messungen. Bereiche: plausible Bandbreite (Register/Empirie), bewusst eher weit.

Jeder Faktor hat:
  name     – Kurzname für Tabellen und Grafiken
  art      – "szenario": Schlüssel in abm.STANDARD_SZENARIO (ggf. mit Unterschlüssel)
             "merkmal":  Anteil eines Agentenmerkmals (siehe gemeinsam.MERKMALE)
  schluessel, unter – wohin der Wert geschrieben wird
  basis, von, bis   – Grundwert und Bereich
  ganz     – auf ganze Zahl runden (z. B. Stunden, Plätze)
"""
import numpy as np

FAKTOREN = [
    {"name": "Notstrom Läden", "art": "szenario", "schluessel": "notstrom_anteil", "unter": "einkaufen", "basis": 0.08, "von": 0.02, "bis": 0.30},
    {"name": "Notstrom Tankstellen", "art": "szenario", "schluessel": "notstrom_anteil", "unter": "tanken", "basis": 0.02, "von": 0.0, "bis": 0.20},
    {"name": "Notstrom Apotheke/Arzt", "art": "szenario", "schluessel": "notstrom_anteil", "unter": "apotheke_arzt", "basis": 0.05, "von": 0.0, "bis": 0.30},
    {"name": "Diesel-Dauer (h)", "art": "szenario", "schluessel": "notstrom_stunden", "basis": 20, "von": 8, "bis": 72},
    {"name": "Verschiebung Anlaufstelle", "art": "szenario", "schluessel": "anlaufstelle_verschiebung", "basis": -6.0, "von": -8.0, "bis": -4.0},
    {"name": "sozialer Faktor", "art": "szenario", "schluessel": "sozial_faktor", "basis": 1.0, "von": 0.0, "bis": 2.0},
    {"name": "Warnung ab (h)", "art": "szenario", "schluessel": "warnung_ab", "basis": 3, "von": 1, "bis": 12, "ganz": True},
    {"name": "Wärmeplätze", "art": "szenario", "schluessel": "waerme_plaetze", "basis": 11, "von": 5, "bis": 22, "ganz": True},
    {"name": "kennt Leuchtturm (Anteil)", "art": "merkmal", "schluessel": "anteil_kennt_anlaufstelle", "basis": 0.24, "von": 0.10, "bis": 0.90},
    {"name": "Kapazität Leuchtturm", "art": "szenario", "schluessel": "kapazitaet", "unter": "anlaufstelle", "basis": 13, "von": 6, "bis": 26},
    {"name": "Aufstockung nach Warnung", "art": "szenario", "schluessel": "warnung_kapazitaet", "unter": "anlaufstelle", "basis": 2.0, "von": 1.0, "bis": 3.0},
    {"name": "Kapazität Läden", "art": "szenario", "schluessel": "kapazitaet", "unter": "einkaufen", "basis": 96, "von": 48, "bis": 192},
    {"name": "Lager Läden", "art": "szenario", "schluessel": "lager", "unter": "einkaufen", "basis": 2000, "von": 1000, "bis": 4000},
    {"name": "Folgegang-Rate", "art": "szenario", "schluessel": "folge_rate", "basis": 0.2, "von": 0.1, "bis": 0.4},
    {"name": "Nacht-Faktor", "art": "szenario", "schluessel": "nacht_faktor", "basis": 0.15, "von": 0.05, "bis": 0.40},
    {"name": "Akutrate je Tag", "art": "szenario", "schluessel": "akut_rate_pro_tag", "basis": 0.01, "von": 0.005, "bis": 0.02},
    # Seit Nachtrag 11 (C) setzt abm.py den Batterieradio-Anteil selbst (Regler batterieradio_anteil,
    # Status quo 25 %); eine Änderung der Agententabelle würde überschrieben. Bereich: 15 % bis
    # 50 % (Spanien 2025). Abweichung von der Präregistrierung (dort 0,30–0,60 als Merkmal).
    {"name": "Batterieradio (Anteil)", "art": "szenario", "schluessel": "batterieradio_anteil", "basis": 0.25, "von": 0.15, "bis": 0.50},
    # Neu seit Nachtrag 11: Anteil der Haushalte mit vollständiger BBK-Vorsorge (Status quo 10 %,
    # Spanne laut szenario.json 5–20 %). Nachträglich aufgenommen (Abweichung Nr. 5).
    {"name": "BBK-Vorsorge (Anteil)", "art": "szenario", "schluessel": "bbk_anteil", "basis": 0.10, "von": 0.05, "bis": 0.20},
]

# Zielgrößen: Name -> Funktion(DataFrame eines Laufs) -> Zahl
ZIELE = {
    "versorgungsgrad": lambda df: float(df["versorgungsgrad"].mean()),
    "anteil_luecke_lang": lambda df: float(df["je_luecke_lang"].iloc[-1]),   # ≥ 12 h am Stück unversorgt (kumulativ)
    "schutzgrad": lambda df: float(df["schutzgrad"].mean()),
    # Spitze von K nur über Stunden, in denen der Leuchtturm besetzt ist (Kapazität > 0).
    # Grund (Befund aus dem Rauchtest): Vor der Besetzung (anlaufstelle_ab = 2) rechnet abm.py
    # K = Nachfrage / max(Kapazität, 1); kommt die Warnung schon in Stunde 1, entstehen so
    # künstliche Spitzen von K ≈ 20 an einem noch geschlossenen Leuchtturm.
    "leuchtturm_last": lambda df: float(df.loc[df["kapazitaet_eff_anlaufstelle"] > 0,
                                               "kritikalitaet_anlaufstelle"].max()),
    "leuchtturm_nutzer": lambda df: float(df["je_anlaufstelle"].iloc[-1]),
}
ZIEL_TEXT = {"versorgungsgrad": "Versorgungsgrad (Mittel)", "anteil_luecke_lang": "≥ 12 h unversorgt",
             "schutzgrad": "Schutzgrad (Mittel)", "leuchtturm_last": "Leuchtturm-Last (Spitze K)",
             "leuchtturm_nutzer": "Leuchtturm-Nutzer"}


def wert(f, u):
    """u in [0, 1] -> Wert im Bereich des Faktors."""
    v = f["von"] + u * (f["bis"] - f["von"])
    return int(round(v)) if f.get("ganz") else float(v)


def einstellungen(werte, faktoren=FAKTOREN, basis_szenario=None):
    """Werte (gleiche Reihenfolge wie faktoren) -> (szenario_dict, merkmal_aenderungen).
    Faktoren, die nicht variiert werden, fehlen einfach (dann gilt der Standard)."""
    sz = dict(basis_szenario or {})
    merkmale = {}
    for f, v in zip(faktoren, werte):
        if f["art"] == "merkmal":
            merkmale[f["schluessel"]] = v
        elif "unter" in f:
            sz[f["schluessel"]] = {**sz.get(f["schluessel"], {}), f["unter"]: v}
        else:
            sz[f["schluessel"]] = v
    return sz, merkmale


# =============================================================================================
# Version 2: Design S (Sensitivität der Annahmen über ihre Spannen)
# =============================================================================================
# Begriffe (einheitlich seit der Abschlussprüfung V2, 20.12.2026):
#   Design A  – vollfaktorieller Szenarioplan (bestätigend, präregistriert)
#   Design B  – Storylines (nur Darstellung, keine eigene Rechnung)
#   Design C  – Scenario Discovery / RDM (erkundend)
#   Design S  – DIESE Sensitivitätsanalyse: unsichere Annahmen über ihre Spannen aus
#               daten/szenario.json (früher in szenario.json/AENDERUNGEN_C.md „Design B“ genannt)
#   Modul B   – Herdenschutz durch Vorsorge
#
# Alle Werte sind gesetzte ANNAHMEN mit der Spanne, die C in daten/szenario.json begründet hat
# (Blöcke netz_v2, kraefte_v2, v2_basis.begruendung, faktoren_v2.S.begruendung, regler).
# Der Grundwert ("basis") wird NICHT hier festgelegt, sondern zur Laufzeit aus dem Modell gelesen
# (abm.STANDARD_SZENARIO + V2-Basis), damit diese Datei nie von abm.py abweicht.
# art "schalter": ein Ein/Aus-Schalter; u < 0,5 heißt aus, sonst an (Morris-Stufen 0, 1/3 → aus;
# 2/3, 1 → an).
FAKTOREN_V2 = [
    # Nachbarschaftshilfe und Netz (netz_v2)
    {"name": "Hilfe-Rate je Tag", "art": "szenario", "schluessel": "hilfe_rate_tag", "von": 0.0, "bis": 0.8},
    {"name": "Hilfe-Budget (h)", "art": "szenario", "schluessel": "hilfe_budget_h", "von": 24.0, "bis": 96.0},
    {"name": "Nachsehen-Rate je Tag", "art": "szenario", "schluessel": "nachsehen_rate_tag", "von": 0.1, "bis": 0.9},
    {"name": "Warnung im Haus (Rate)", "art": "szenario", "schluessel": "netz_haus_rate", "von": 0.3, "bis": 0.9},
    {"name": "Warnung per Telefon (Rate)", "art": "szenario", "schluessel": "netz_telefon_rate", "von": 0.1, "bis": 0.6},
    {"name": "Warnung in Gruppen (Rate)", "art": "szenario", "schluessel": "netz_gruppe_rate", "von": 0.1, "bis": 0.6},
    # Winter und Wasser (v2_basis.begruendung, faktoren_v2.S.begruendung)
    {"name": "Leitungsfrost: Frostsumme (K·h)", "art": "szenario", "schluessel": "leitung_frost_gradstunden", "von": 100.0, "bis": 400.0},
    {"name": "Leitungsfrost: Raum (°C)", "art": "szenario", "schluessel": "leitung_frost_temperatur", "von": 4.0, "bis": 10.0},
    {"name": "Kälte: Akku-Faktor", "art": "szenario", "schluessel": "kaelte_akku_faktor", "von": 1.2, "bis": 2.0},
    {"name": "Kälte: Akut-Faktor", "art": "szenario", "schluessel": "kaelte_akut_faktor", "von": 1.2, "bis": 2.0},
    {"name": "Kälte: Akut-Faktor Pflege", "art": "szenario", "schluessel": "pflege_kaelte_akut_faktor", "von": 2.0, "bis": 5.0},
    {"name": "Akutrate je Tag", "art": "szenario", "schluessel": "akut_rate_pro_tag", "von": 0.003, "bis": 0.01},
    # Mobilität (v2_basis.begruendung.tank_modul)
    {"name": "genug Sprit (Anteil)", "art": "szenario", "schluessel": "tank_genug_anteil", "von": 0.4, "bis": 0.9},
    # Kräfte (kraefte_v2)
    {"name": "Notfälle im Ausfall (Faktor)", "art": "szenario", "schluessel": "notfall_ausfall_faktor", "von": 1.0, "bis": 4.0},
    {"name": "lebenserhaltende Geräte (Anteil)", "art": "szenario", "schluessel": "geraet_lebenserhaltend_anteil", "von": 0.01, "bis": 0.10},
    {"name": "RTW tags", "art": "szenario", "schluessel": "rtw_tag", "von": 2, "bis": 6, "ganz": True},
    {"name": "Feuerwehr: Kräfte je 2.500", "art": "szenario", "schluessel": "fw_kraefte_je_2500", "von": 7.0, "bis": 18.0},
    {"name": "Feuerwehr: selbst betroffen", "art": "szenario", "schluessel": "fw_betroffen", "von": 0.1, "bis": 0.3},
    {"name": "Diesel-Nachschub Heime (Schalter)", "art": "schalter", "schluessel": "fw_diesel_nachschub"},
    {"name": "Diesel: Kräfte je Heim", "art": "szenario", "schluessel": "fw_diesel_kraefte_je_heim", "von": 0.25, "bis": 1.0},
    {"name": "Pflege: Besuche je Kraft und Tag", "art": "szenario", "schluessel": "pflege_besuche_je_kraft_tag", "von": 6.0, "bis": 14.0},
    {"name": "Pflege: Mehraufwand", "art": "szenario", "schluessel": "pflege_mehraufwand", "von": 0.0, "bis": 0.5},
    # Regler aus V1 (regler in szenario.json)
    {"name": "BBK-Vorsorge (Anteil)", "art": "szenario", "schluessel": "bbk_anteil", "von": 0.05, "bis": 0.20},
    {"name": "Batterieradio (Anteil)", "art": "szenario", "schluessel": "batterieradio_anteil", "von": 0.20, "bis": 0.50},
]
# Nicht als Morris-Faktor: n_isoliert (0–0,5) ist ein Schalter der Bevölkerung (anderes Netz je
# Wert, neuer Ladevorgang). Er wird in Design S als eigener Zusatzlauf mit 0 / 0,25 / 0,5 gerechnet.

# Lagen, in denen Design S rechnet (Zellen von Design A; S = Winter-Kopplungen an wie im Hauptlauf).
# In "alle_an" überschreiben die Werte von Design S die Stufen von Design A (z. B. Faktor F setzt
# fw_kraefte_je_2500 = 7; variiert Design S diesen Wert, gilt der Wert aus Design S).
LAGEN_V2 = {"R0": {"S": 1},
            "alle_an": {"K": 1, "W": 1, "H": 1, "F": 1, "N": 1, "M": 1, "A": 1, "S": 1}}

# Zielgrößen von Version 2: je Gruppe (Stadt, G1) die Maße der Präregistrierung V2.
# Eingabe: Gruppentabelle EINES Laufs (abm.simuliere(..., gruppen_ausgabe=True)[1]), Teil "alle".
ZIELE_V2_MASSE = {"Y1": "schwere Mehrfach-Deprivation (Anteil)",
                  "Y2": "Deprivations-Personenstunden (h)",
                  "Y5c": "Stunden mit offenem schwerem Notfall je 1.000"}
ZIELE_V2_GRUPPEN = ["stadt", "G1"]
ZIEL_TEXT_V2 = {f"{m}_{g}": f"{m} {'Stadt' if g == 'stadt' else g}: {t}"
                for g in ZIELE_V2_GRUPPEN for m, t in ZIELE_V2_MASSE.items()}


def ziele_v2(gruppen_df):
    """Gruppentabelle eines Laufs -> {"Y1_stadt": …, "Y2_G1": …, …}."""
    g = gruppen_df[gruppen_df["teil"] == "alle"].set_index("gruppe")
    return {f"{m}_{gr}": float(g.loc[gr, m]) for gr in ZIELE_V2_GRUPPEN for m in ZIELE_V2_MASSE}


def basis_v2(lage="R0"):
    """Grundwerte der V2-Faktoren in einer Lage, aus dem Modell gelesen (nicht hier gesetzt)."""
    import abm
    faktoren, basis = abm.faktoren_laden()
    sz = abm.szenario_zusammenbauen(abm.zelle_szenario(LAGEN_V2[lage], faktoren, basis))
    return {f["schluessel"]: sz[f["schluessel"]] for f in FAKTOREN_V2}


def wert_v2(f, u):
    """Wie wert(), aber Schalter: u < 0,5 -> False, sonst True."""
    if f["art"] == "schalter":
        return bool(u >= 0.5)
    return wert(f, u)


def u_basis_v2(f, basis):
    """Grundwert -> Lage im Einheitsintervall (für Grafiken; Schalter: an = 1)."""
    if f["art"] == "schalter":
        return 1.0 if basis else 0.0
    return (basis - f["von"]) / (f["bis"] - f["von"])
