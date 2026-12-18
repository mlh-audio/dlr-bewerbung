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
