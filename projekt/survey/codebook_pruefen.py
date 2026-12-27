"""
Codebook prüfen und als Markdown ausgeben
=========================================

Was das Skript macht:
  1. Es sammelt ALLE Größen, die das agentenbasierte Modell benutzt:
       - die geschätzten Parameter aus daten/parameter.json
         (z. B. handeln.nachbarn, aktion.tanken.auto, sd_person, game_verschiebung)
       - die Verhaltensannahmen aus abm.STANDARD_SZENARIO
         (z. B. geduld_stunden, reichweite_ohne_netz – bisher gesetzt, nicht erhoben)
  2. Es prüft, ob jede dieser Größen – und jede Spalte von daten/personen.csv – in survey/codebook.csv (Spalte
     "modellparameter") mindestens einer Frage zugeordnet ist.
     -> Abbruch mit Fehlermeldung, wenn etwas fehlt.
  3. Es schreibt survey/codebook.md: eine lesbare Fassung des Codebooks plus die
     Rückverfolgung "Modellparameter -> Frage(n)".

Die einzige Quelle ist codebook.csv. codebook.md wird daraus erzeugt und sollte
nicht von Hand geändert werden.

Aufruf:  .venv/bin/python survey/codebook_pruefen.py
"""
import fnmatch
import json
import sys
from pathlib import Path

import pandas as pd

SURVEY = Path(__file__).parent
ORDNER = SURVEY.parent
sys.path.insert(0, str(ORDNER))
from abm import STANDARD_SZENARIO  # noqa: E402  (nur lesen; abm.py gehört Paket C)

# Einstellungen in STANDARD_SZENARIO, die KEIN Verhalten der Bevölkerung beschreiben,
# sondern das Szenario oder die Infrastruktur. Sie kommen nicht aus einer Befragung.
KEINE_BEFRAGUNGSGROESSE = {
    "n_seite": "Modellgröße (Anzahl Agenten), Rechenentscheidung",
    "stunden": "Dauer des simulierten Stromausfalls, Szenario-Einstellung",
    "warnung_ab": "Zeitpunkt der Warnung, Szenario/Maßnahme (die WIRKUNG der Warnung kommt aus Frage VT, handeln.warnung)",
    "sozial_faktor": "Multiplikator für Sensitivitätsanalysen (Basis ist handeln.nachbarn)",
    "absicht_korrektur": "Schalter, ob die Game-Verschiebung angewendet wird (Wert selbst: game_verschiebung)",
    "netzausfall_ab": "Zeitpunkt des Mobilfunkausfalls, Szenario-Einstellung (die Verhaltensreaktion darauf erheben KV/KI/MB05)",
    "kaelte_ab": "Beginn der Kältewelle, Szenario-Einstellung (die Verhaltensreaktion darauf erheben KV/KS/KH/KT/KW)",
    "notstrom_anteil": "Anteil der Einrichtungen je Service mit Notstrom: Infrastrukturdaten (Betreiber, KRITIS-Kataster), keine Bevölkerungsbefragung",
    "rest_ohne_strom": "Restkapazität je Service ohne Strom: Infrastrukturdaten (Betreiber), keine Bevölkerungsbefragung",
    "notstrom_stunden": "Laufzeit der Notstromversorgung je Service (Tankvolumen, Nachbetankung): Infrastrukturdaten, keine Bevölkerungsbefragung",
    "kapazitaet": "Kapazität der Einrichtungen: Infrastrukturdaten (digitaler Zwilling, Betreiber), keine Bevölkerungsbefragung",
    # Nachtrag 6 von Thread C (17.12.2026): Tagesrhythmus, Öffnungszeiten, Lager, Aufstockung nach Warnung
    "startzeit_uhr": "Uhrzeit des Ausfallbeginns, Szenario-Einstellung (in den Vignetten 7 Uhr, passend zum Standard)",
    "nacht_von": "Beginn der Nachtstunden, Szenario-Einstellung (die Verhaltensreaktion darauf: nacht_faktor, VH Zeitraum 3)",
    "nacht_bis": "Ende der Nachtstunden, Szenario-Einstellung",
    "oeffnungszeiten": "Öffnungszeiten je Service: Betreiberdaten, keine Bevölkerungsbefragung",
    "geschlossen_rest": "Notdienst-Kapazität außerhalb der Öffnungszeit: Betreiber-/Kammerdaten, keine Bevölkerungsbefragung",
    "lager": "Lagerbestand je Service: Daten des Handels und der Betreiber (Ernährungsnotfallvorsorge), keine Bevölkerungsbefragung",
    "nachlieferung_pro_tag": "Nachlieferung je Tag: Logistik- und Betreiberdaten, keine Bevölkerungsbefragung",
    "warnung_kapazitaet": "Aufstockung der Kapazität nach einer Warnung: Maßnahme der Behörden, Szenario-Einstellung",
    "warnung_kapazitaet_vorlauf": "Vorlauf der Aufstockung in Stunden: Maßnahme der Behörden, Szenario-Einstellung",
    # Wetter (aus daten/szenario.json, 17.12.2026): Szenario-Einstellung wie im Fragebogentext
    "temperatur_aussen": "Außentemperatur tagsüber, Szenario-Einstellung aus daten/szenario.json (im Vignettentext genannt)",
    "temperatur_aussen_nacht": "Außentemperatur nachts, Szenario-Einstellung aus daten/szenario.json (im Vignettentext genannt)",
    "tag_von_uhr": "Beginn der Tageshelligkeit, Szenario-Einstellung (Januar)",
    "tag_bis_uhr": "Ende der Tageshelligkeit, Szenario-Einstellung (Januar)",
    "kaelte_temperatur_aussen": "Außentemperatur tagsüber in der Kältewelle, Szenario-Einstellung (Compound-Text)",
    "kaelte_temperatur_aussen_nacht": "Außentemperatur nachts in der Kältewelle, Szenario-Einstellung (Compound-Text „bis −12 °C“)",
    "temperatur_start": "Innentemperatur bei Ausfallbeginn: Gebäudedaten bzw. Standardannahme (20 °C), keine Befragungsgröße",
    # Review 3 (17.12.2026): Infrastruktur und Szenario-Schalter von Paket C
    "netz_kurve": "Anteil funktionierender Mobilfunkstandorte über die Zeit: technische Annahme (Review 3, Teil 2), keine Befragungsgröße",
    "mast_block": "Versorgungsgebiet eines Mastes im Gitter: technische Annahme",
    "akku_start_min": "Handy-Akku zu Beginn: technische Annahme (Powerbank VO03_03 wäre eine Erweiterung)",
    "akku_start_max": "Handy-Akku zu Beginn: technische Annahme",
    "akku_verbrauch": "Akkuverbrauch pro Stunde: technische Annahme",
    "akku_verbrauch_ohne_netz": "Akkuverbrauch ohne Netz: technische Annahme",
    "wasser_kurve": "Anteil der Haushalte mit Leitungswasser über die Zeit: Annahme zur Wasserversorgung (örtlicher Versorger, zu prüfen)",
    "karte_braucht_netz": "Kartenzahlung nur mit Netz: technische Annahme",
    "sirene_reichweite": "Anteil im Hörbereich einer Sirene: Infrastruktur-Annahme (WK01_05 misst nur die Selbstauskunft)",
    "diesel_nachschub": "welche Dienste nachgetankt werden: Maßnahme, Szenario-Einstellung",
    "bbk_vorsorge": "Szenario-Schalter „alle Haushalte nach BBK“",
    "bbk_vorrat_tage": "BBK-Empfehlung (10 Tage), feste Setzung aus dem Ratgeber",
    # Nachtrag 10 von C (17.12.2026); Begründungen in daten/szenario.json, abm_annahmen
    "anlaufstelle_ab": "Besetzung der Anlaufstelle ab Stunde 2: Organisation der Feuerwehr, keine Befragungsgröße",
    "lautsprecher_vorlauf": "Vorlauf der Lautsprecherwagen nach der Warnung: Maßnahme der Behörden",
    "lautsprecher_nur_tags": "Lautsprecherwagen nur tagsüber: Maßnahme der Behörden",
    "versorgung_luecke_stunden": "Leistungsmaß (ab 12 h ohne Essen/Wasser unversorgt), keine Verhaltensannahme",
    "akut_rate_pro_tag": "Häufigkeit akuter Erkrankungen: epidemiologische Annahme, nicht per Befragung messbar",
    "akut_schwer_anteil": "Anteil schwerer Akutfälle: medizinische Annahme",
    "rettungsdienst_pro_stunde": "Einsatzkapazität des Rettungsdienstes: Infrastruktur",
    "waerme_plaetze": "Plätze in der Wärmestube: Infrastruktur",
    "auto_laden_pro_fahrt": "Handy-Laden im Auto: technische Annahme",
    "leuchtturm_laden": "Handy-Laden an der Anlaufstelle: technische Annahme",
    "einkauf_kosten_euro": "Kosten je Einkauf: Preisannahme (Bundesbank-Wert, zu prüfen)",
    "bus_shuttle_ab": "Shuttle-Verkehr ab Stunde x: Szenario-Einstellung",
    "folgegang_modus": "Modellierungsentscheidung (Folgegänge nur bei Bedarf), keine Befragungsgröße",
    "anlaufstelle_verschiebung": "Kalibrierung der Zielwahl an einen Messwert (Berlin 2025): ersetzt keine Befragungsgröße, korrigiert sie",
    "bbk_anteil": "Szenario-Regler: Anteil der Haushalte, die nach BBK vorsorgen (0–1). Gesetzt, keine Befragungsgröße; der Ist-Stand kommt aus bbk_index (VO01–VO04, Seite 6)",
    "batterieradio_anteil": "Szenario-Regler: Anteil der Haushalte mit Batterie-/Kurbelradio (Status quo und Sensitivität gesetzt). Keine Befragungsgröße; der Ist-Stand kommt aus kanal_batterieradio (WK01_04)",
    # V2 von C (19.12.2026): Schalter, Organisation, Infrastruktur, KRITIS, Netz
    "mast_redundanz": "Schalter Mastmodell (Standorte je Zelle): Technik",
    "winter_kopplungen": "Schalter Winter-Kopplungen: Szenario-Einstellung",
    "kaelte_akku_faktor": "Akkuverbrauch bei Kälte: technische Annahme",
    "kaelte_mast_faktor": "Mast-Ausfall bei Frost: technische Annahme",
    "kaelte_akut_faktor": "Akutrate bei Kälte: medizinische Annahme",
    "pflege_kaelte_akut_faktor": "Akutrate Pflegebedürftiger bei Kälte: medizinische Annahme",
    "leitung_frost_temperatur": "Einfrieren der Wasserleitung: technische Annahme",
    "feuerwehr_geteilt": "Schalter Feuerwehr zwischen Einsatz und Leuchtturm geteilt: Organisation",
    "kraefte_kapazitaet": "Anliegen je Kraft und Stunde: Organisation",
    "feuerwehr_bindung": "im Einsatz gebundene Kräfte: Organisation",
    "feuerwehr_kaelte_bindung": "zusätzliche Bindung in der Kältewelle: Organisation",
    "feuerwehr_mindest_kraefte": "Mindestbesetzung Leuchtturm: Organisation",
    "feuerwehr_je_einsatz": "Kräfte je Einsatz: Organisation",
    "kritis_gesundheit": "Schalter Gesundheits-KRITIS: Szenario-Einstellung",
    "rd_referenz_dauer": "Einsatzdauer Rettungsdienst: Infrastruktur",
    "rd_uebergabe_min": "Versorgung und Übergabe in der Klinik: Infrastruktur",
    "kinderklinik_nur_kinder": "Aufnahmeregel der Kinderklinik: Infrastruktur",
    "kritis_heime": "Schalter Pflegeheime: Szenario-Einstellung",
    "heim_vorrat_tage": "Vorrat der Pflegeheime: Einrichtungen, nicht Haushalte",
    "heim_tau_faktor": "Auskühlen großer Gebäude: technische Annahme",
    "dialyse_anteil": "Anteil Dialysepatienten: Statistik (Gesundheitsdaten werden dazu nicht erfragt)",
    "dialyse_intervall": "Dialyse-Rhythmus: medizinische Annahme",
    "dialyse_toleranz": "Toleranz nach verpasster Dialyse: medizinische Annahme",
    "netz_v2": "Hauptschalter Netz V2: Szenario-Einstellung",
    "komplexe_ansteckung": "Schalter komplexe Ansteckung: Modellierungsentscheidung (die Vignette variiert Anteile, keine Kontaktzahlen)",
    "ansteckung_min_kontakte": "Mindestkontakte bei komplexer Ansteckung: Modellierungsentscheidung",
    "geruechte_anteil": "Anteil falscher Netz-Warnungen: nur Sensitivität",
    "hilfe_stunden_tag": "Verteilung der Hilfe auf Tagstunden: Modellierungsentscheidung",
    "hilfe_menge_h": "Menge einer Hilfe (eine Tagesration): Annahme (Frage H2 wurde nicht aufgenommen)",
    "hilfe_budget_h": "Hilfe-Budget je Haushalt: Annahme (Frage H2 wurde nicht aufgenommen)",
    "hilfe_budget_faktor": "Faktor auf das Hilfe-Budget: Sensitivität",
    "nachsehen_alter": "Zielgruppe des Nachsehens (ab 75): Setzung",
    "pflegedienst_besuch_h": "Besuchstakt ambulanter Dienste: Organisation",
    "pflegedienst_sprit_h": "Spritreichweite der Dienste: Infrastruktur",
    "pflegedienst_rest": "Touren ohne Nachtanken: Infrastruktur",
    "einwohner_faktor": "Skalierung auf die Einwohnerzahl (Karte, ganze Stadt): technische Einstellung",
    "aufstockung_ab": "Zeitpunkt der Kapazitätsaufstockung (mit der Warnung, nie oder ab Stunde x): Maßnahme der Behörden, Szenario-Einstellung",
    # V2, Teil 2 (nachgetragen 26.12.2026): Schalter, Technik, Organisation und medizinische Annahmen.
    # Quelle und Spanne je Wert stehen im Annahmen-Register (report/annahmen_register_v2.md) bzw. in abm.py.
    "y1_kaelte_grad": "Definition des Maßes Y1 (ab welchem Kältegrad ausgekühlt), keine Verhaltensannahme",
    "y1_info": "Definition des Maßes Y1 (wann Information fehlt), keine Verhaltensannahme",
    "notruf_vorrang": "Ablauf des Notrufs am Leuchtturm: Organisation",
    "leitung_frost_modus": "Regel für das Einfrieren der Leitungen: Modellierungsentscheidung",
    "leitung_frost_gradstunden": "Frostsumme bis zum Einfrieren: technische Annahme",
    "tank_modul": "Schalter Tankfüllstand je Haushalt: Modellierungsentscheidung",
    "tank_genug_anteil": "Anteil der Autos mit genug Sprit: Annahme. Wäre per Befragung messbar, eine Frage dazu fehlt bisher",
    "festnetz_usv_anteil": "Anteil der Festnetzanschlüsse mit Batterie: technische Annahme. Eine Frage dazu fehlt bisher",
    "einsatz_arten": "Schalter Notfälle aus der Grundrate des Rettungsdienstes: Modellierungsentscheidung",
    "notfall_je_1000_jahr": "Notfälle je 1.000 Einwohner und Jahr: Rettungsdienststatistik",
    "notfall_ausfall_faktor": "Mehr Notfälle im Ausfall: Annahme aus Einsatzzahlen, nicht per Befragung messbar",
    "geraet_einsatz": "Schalter leerer Geräteakku wird Notfall: Modellierungsentscheidung",
    "geraet_akku_min_h": "Akkulaufzeit medizinischer Geräte: technische Annahme",
    "geraet_akku_max_h": "Akkulaufzeit medizinischer Geräte: technische Annahme",
    "geraet_ersatz_anteil": "Anteil mit Ersatzakku oder Sauerstoffflasche: Annahme. MB07 fragt nur, ob ein Gerät da ist",
    "geraet_lebenserhaltend_anteil": "Anteil lebenserhaltender Geräte: medizinische Annahme. MB07 fragt nur, ob ein Gerät da ist",
    "rd_pool": "Schalter Rettungsdienst als Pool aus Wagen: Modellierungsentscheidung",
    "rtw_tag": "Rettungswagen tags: Infrastruktur",
    "rtw_nacht": "Rettungswagen nachts: Infrastruktur",
    "rtw_verstaerkung": "Zusätzliche Rettungswagen: Organisation",
    "rtw_verstaerkung_ab_h": "Beginn der Verstärkung: Organisation",
    "rd_anfahrt_min": "Anfahrt des Rettungsdienstes: Bedarfsplan",
    "rd_versorgung_min": "Versorgung vor Ort: Annahme zum Rettungsdienst",
    "fahrzeit_faktor_ausfall": "Längere Fahrzeiten im Ausfall: Verkehrsannahme",
    "rd_transporte_je_h_100k": "Krankentransporte, die Wagen binden: Einsatzdaten",
    "rd_transport_dauer_h": "Dauer je Krankentransport: Annahme zum Rettungsdienst",
    "rtw_sprit_h": "Spritreichweite der Rettungswagen: Infrastruktur",
    "rtw_ohne_sprit": "Einsatzbereite Wagen ohne Tankstelle: Infrastruktur",
    "fw_pool": "Schalter Feuerwehr als gemeinsamer Personalpool: Modellierungsentscheidung",
    "fw_kraefte_je_2500": "Einsatzkräfte je 2.500 Einwohner: Organisation",
    "fw_betroffen": "Anteil nicht verfügbarer Einsatzkräfte: Annahme, keine Bevölkerungsbefragung",
    "fw_alarm_h": "Dauer der Alarmierung: Organisation",
    "fw_schicht_ab_h": "Beginn des Schichtbetriebs: Organisation",
    "fw_brand_je_h_100k": "Brand- und CO-Einsätze: Annahme aus der Literatur",
    "fw_kraefte_je_brand": "Kräfte je Brandeinsatz: Organisation",
    "fw_brand_dauer_h": "Dauer je Brandeinsatz: Organisation",
    "fw_notstrom_heime_ab_h": "Beginn der Notstromhilfe für Heime: Organisation",
    "fw_kraefte_je_heim": "Kräfte je versorgtem Heim: Organisation",
    "fw_aggregat_diesel_h": "Laufzeit eines Aggregats ohne Nachschub: technische Annahme",
    "fw_aggregat_ausfall_h": "Ausfallwahrscheinlichkeit eines Aggregats: technische Annahme",
    "fw_diesel_nachschub": "Schalter Dieselnachschub für Heime: Organisation",
    "fw_diesel_kraefte_je_heim": "Kräfte für den Dieselnachschub: Organisation",
    "fw_aufzug_kraefte": "Kräfte für Aufzugrettungen: Organisation",
    "pflege_v3": "Schalter Pflegedienst mit Personal und Triage: Modellierungsentscheidung",
    "pflege_besuche_je_kraft_tag": "Besuche je Pflegekraft und Tag: Organisation",
    "pflege_reserve": "Personalreserve der Pflegedienste: Organisation",
    "pflege_betroffen": "Anteil ausfallender Pflegekräfte: Annahme, keine Bevölkerungsbefragung",
    "pflege_kinder_ab_h": "Beginn fehlender Kinderbetreuung bei Pflegekräften: Annahme",
    "pflege_kinder": "Ausfall durch fehlende Kinderbetreuung: Annahme",
    "pflege_erschoepfung_ab_h": "Beginn der Erschöpfung bei Pflegekräften: Annahme",
    "pflege_erschoepfung": "Leistung bei Erschöpfung: Annahme",
    "pflege_mehraufwand": "Längere Besuche im Ausfall: Annahme aus der Literatur",
    "pflege_mehraufwand_kaelte": "Längere Besuche bei Kälte: Annahme",
    "pflege_ohne_netz": "Leistung der Pflegedienste ohne Mobilfunk: Annahme",
    "pflege_p3_intervall_h": "Abstand der Besuche mit niedriger Dringlichkeit: Organisation",
    "pflege_spaet_p1_h": "Ab wann ein dringender Besuch als verpasst zählt: Definition",
    "pflege_spaet_p23_h": "Ab wann ein weniger dringender Besuch als verpasst zählt: Definition",
    "platzhalter_gruppen": "Pseudogruppen für den Platzhalter-Test: technische Einstellung",
    "modul_b_alpha": "Anteil vorsorgender Haushalte in Modul B: Versuchsplan",
    "modul_b_arm": "Welche Gruppen ihren Stand behalten: Versuchsplan",
    "modul_b_verteilung": "Räumliche Verteilung der Vorsorge: Versuchsplan",
    "modul_b_wege_aus": "Abgeschaltete Wirkungswege: Versuchsplan",
    "modul_b_buendel": "Welche Vorsorge zugeteilt wird: Versuchsplan",
    "modul_b_gewichte": "Neigung zur Vorsorge bei geklumpter Verteilung: Annahme des Versuchsplans",
}


# Einträge in parameter.json, die keine Verhaltensgröße sind, sondern eine Auswertungsentscheidung
# Ein Schlüssel gilt auch für alles darunter (z. B. "messung" für messung.cfa.CFI).
KEIN_BEFRAGUNGSPARAMETER = {
    "link": "Link-Funktion des Hazardmodells (z. B. cloglog), Entscheidung in 02_auswertung.py",
    "handeln_kovarianz": "Kovarianzmatrix der geschätzten handeln-Koeffizienten (Unsicherheit für das ABM); "
                         "Nebenprodukt der Schätzung, die Rückverfolgung läuft über handeln.*",
    "messung": "Gütemaße des Messmodells (CFA-Fit, Omega je Skala) aus 02_auswertung.py; beschreiben die "
               "Messung, sind aber keine Modellgröße (Plan: survey/messmodell_plan.md)",
}


def _kein_befragungsparameter(pfad):
    return any(pfad == k or pfad.startswith(k + ".") for k in KEIN_BEFRAGUNGSPARAMETER)


def _blaetter(d, praefix=""):
    """Alle Blätter eines verschachtelten dict als Punkt-Pfade, z. B. 'padm.empfang.app'.
    Listen (z. B. 'aktionen') gelten als ein Blatt."""
    for k, v in d.items():
        pfad = f"{praefix}{k}"
        if isinstance(v, dict):
            yield from _blaetter(v, pfad + ".")
        else:
            yield pfad


def benoetigte_parameter():
    """Liste aller Modellgrößen als Punkt-Pfade, z. B. 'aktion.tanken.auto'.
    Seit 17.12.2026 generisch: neue Schlüssel in parameter.json (z. B. reaktion.*, padm.*
    für PMT/PADM) werden automatisch mitgeprüft und müssen im Codebook einer Frage
    zugeordnet sein."""
    param = json.loads((ORDNER / "daten" / "parameter.json").read_text())
    namen = [n for n in _blaetter(param) if not _kein_befragungsparameter(n)]
    annahmen = [k for k in STANDARD_SZENARIO if k not in KEINE_BEFRAGUNGSGROESSE]
    return namen, annahmen


def main():
    cb = pd.read_csv(SURVEY / "codebook.csv", sep=";", dtype=str, keep_default_na=False)
    # Spalte "modellparameter" kann mehrere Muster enthalten, getrennt durch Leerzeichen;
    # '*' ist ein Platzhalter (aktion.*.auto gilt für alle drei Aktionen).
    zuordnung = [(row.kennung, m) for row in cb.itertuples()
                 for m in row.modellparameter.split() if m != "-"]

    geschaetzt, annahmen = benoetigte_parameter()
    rueckverfolgung, fehlt = [], []
    for art, liste in [("geschätzt (parameter.json)", geschaetzt),
                       ("Annahme (abm.STANDARD_SZENARIO)", annahmen)]:
        for p in liste:
            fragen = sorted({k for k, muster in zuordnung if fnmatch.fnmatch(p, muster)})
            rueckverfolgung.append((p, art, ", ".join(fragen)))
            if not fragen:
                fehlt.append(p)

    # Umgekehrt: verweist das Codebook auf Parameter, die es gar nicht gibt (Tippfehler)?
    alle = set(geschaetzt) | set(STANDARD_SZENARIO)
    verwaist = sorted({m for _, m in zuordnung if not any(fnmatch.fnmatch(p, m) for p in alle)})

    # Jede Spalte der Befragtendatei (daraus entsteht die synthetische Bevölkerung)
    # muss ebenfalls auf eine Frage zurückgehen.
    pipeline_namen = {n.strip() for x in cb.pipeline_variable for n in x.split(",")}
    spalten = pd.read_csv(ORDNER / "daten" / "personen.csv", nrows=0).columns
    ohne_frage = [c for c in spalten if c not in pipeline_namen]
    fehlt += [f"personen.csv:{c}" for c in ohne_frage]

    print(f"Codebook: {len(cb)} Einträge")
    print(f"Modellgrößen: {len(geschaetzt)} geschätzte Parameter + {len(annahmen)} Verhaltensannahmen"
          f" + {len(spalten)} Spalten in personen.csv")
    if verwaist:
        # Nur Warnung: Das Codebook darf Parameter nennen, die die Auswertung noch nicht
        # schätzt (z. B. geplante PMT/PADM-Koeffizienten). Tippfehler fallen hier trotzdem auf.
        print("WARNUNG – Codebook nennt Parameter, die (noch) nicht existieren:", ", ".join(verwaist))
    if fehlt:
        print("FEHLER – keiner Frage zugeordnet:", ", ".join(fehlt))
    if fehlt:
        # codebook.md bleibt dann unverändert (vorher wurde es auch bei FEHLER neu geschrieben)
        print("survey/codebook.md NICHT neu geschrieben.")
        sys.exit(1)
    schreibe_markdown(cb, rueckverfolgung)
    print("OK: Jede Modellgröße ist auf mindestens eine Frage zurückführbar.")
    print("Geschrieben: survey/codebook.md")


# ---------------------------------------------------------------------------
# Markdown-Ausgabe
# ---------------------------------------------------------------------------
BLOCKNAMEN = {"D": "Einwilligung", "-": "Automatisch / abgeleitet", "M": "Merkmale",
              "P": "PMT-Skalen", "V": "Kern-Vignetten", "K": "Compound-Vignetten",
              "A": "Verhalten unterwegs und danach", "S": "Serious Game (Verknüpfung)",
              "Game-Log": "Serious-Game-Log (Paket A, game/)",
              "W": "PADM: Warnungen, Akteure, Informationssuche", "Z": "Abschluss"}

EXPORT_TEXT = """
## Vom Export zur Pipeline

Der Export aus SoSci Survey / LimeSurvey ist **breit** (eine Zeile pro Person). Die Pipeline erwartet die Dateien,
die in [`variablen_pmt_padm.md`](variablen_pmt_padm.md) verbindlich beschrieben sind. Kurzfassung:

**Allgemein:** SoSci-Wert −9 („weiß nicht“, „keine Angabe“) und −1 (nicht gezeigt) → fehlend. Ja/Nein-Skalen
(WK01, IQ01) speichert SoSci als 1 = ja, 2 = nein → 1/0. Einfachauswahl „ja/nein“ (MA03, MA04 …): 1 = ja → 1, 2 = nein → 0.

**`daten/personen.csv`** (eine Zeile pro Person): Spalte `pipeline_variable` im Codebook oben, z. B.
`schwere_1..3` = SW01_01..03, `verwund_1..3` = VU01_01..03, `belohn_1..3` = BE01, `wirks_1..3` = RE01,
`selbstw_1..3` = SE01, `kosten_1..3` = RC01, `furcht_1..3` = FU01, `kanal_*` = WK01_01..07, `beachten_*` = BA01,
`verstehen_*` = VS01, `vertrauen_*` = AK01_01..06, `info_suche` = IS01_01, `info_*` = IQ01_01..05,
`mobil_eingeschraenkt` = (MA09 ≥ 2), `bus` = MA10, `pflege` = MA11, `strom_geraet` = MB07, `medikamente_kuehl` = MB08,
`vorrat_tage` = MB03, falls gültig, sonst MB02, bei 21 gekappt.

**`daten/survey_long.csv`** (eine Zeile pro Person × Slot × Zeitraum, 15 Zeilen pro Person)

```
für jede Person, für Slot s = 1..3, für Zeitraum t = 1..5:
    typ        = VT01x0s                                   # 1..32
    warnkanal  = ["keine", "app", "sirene", "nachbar"][(typ - 1) // 8]
    warnung    = 1 wenn warnkanal != "keine", sonst 0
    umwelt     = ((typ - 1) // 4) % 2
    nachbarn   = [0, 0.25, 0.5, 0.75][(typ - 1) % 4]
    stunde     = [3, 12, 24, 48, 72][t - 1]                 # Ende des Zeitraums
    intervall_h= [3, 9, 12, 24, 24][t - 1]                  # Länge des Zeitraums
    antwort    = VH{5*(s-1)+t:02d} - 1                       # SoSci 1–7 -> Code 0–6
    handeln    = 1 wenn antwort in 1..6, sonst 0
    aktion     = ["", "einkaufen", "tanken", "apotheke_arzt", "anlaufstelle", "gebiet_verlassen", "anderes"][antwort]
    vignette   = s - 1;  slot = s
```

**`daten/survey_vignetten.csv`** (eine Zeile pro Person × Slot): Vignettenfaktoren wie oben plus
`reaktion` = ["adaptiv", "informieren", "abwarten", "maladaptiv", "maladaptiv"][RK0s − 1] und
`reaktion_detail` = "horten" bei RK0s = 4, "verdraengen" bei RK0s = 5.

**`daten/compound.csv`**: Compound-Vignetten `KH0s` (SoSci 1–7 → Code 0–6) mit `netz`, `kaelte` aus VT02x0s.

**Echte Daten:** `survey/export_sosci.py <SoSci-Export.csv>` schreibt nach `survey/export/` (nicht veröffentlichen):
`personen_echt.csv` (Spalten wie `daten/personen.csv`, dazu die neuen Spalten `verantwortung_behoerden`, `info_suche_2`,
`info_suche_3`, solange 01 sie noch nicht erzeugt, und `teilnahmecode` am Ende), `survey_long_echt.csv`,
`survey_vignetten_echt.csv`, `compound_echt.csv` (Formate wie oben), `qualitaet_echt.csv` und `ausschluesse.md`
(Flussdiagramm). Person-IDs beginnen bei 1.000.000. Ausschlussstufen: EI01 ≠ 1 (immer), FINISHED ≠ 1, ZS01 = 2,
ZE01 = 2, AC01_01 ≠ 2, TIME_RSI > 2,0 (mit `--alle` nur EI01). Echte und simulierte Daten nie gemeinsam schätzen.
Selbsttest: `--test`.

**`daten/game_long.csv`** kommt direkt aus dem Spiel-Log (Paket A). Die Spalte `person` wird über den Teilnahmecode
`TC01_01` zugeordnet (6 Zeichen, Prüfziffer, Referenz `game/teilnahmecode.py`). Ungültige oder doppelte Codes meldet
`export_sosci.py` und lässt sie leer.
"""


def md_zelle(text):
    return str(text).replace("|", "\\|")


def schreibe_markdown(cb, rueckverfolgung):
    z = ["# Codebook: Befragung zum Verhalten bei einem großflächigen Stromausfall", "",
         "*Automatisch erzeugt aus `survey/codebook.csv` durch `survey/codebook_pruefen.py` – nicht von Hand ändern.*", "",
         "Fragebogen: [`fragebogen.md`](fragebogen.md). **Alle bisher ausgewerteten Daten des Projekts sind simuliert.**", "",
         "**Status-Werte:** *im Modell* = geht heute in `02_auswertung.py`/`abm.py` ein · *abgeleitet* = berechnet aus anderen Variablen · "
         "*Annahme→Erhebung* = ersetzt eine bisher gesetzte Annahme in `abm.py` · *Erweiterung* = erhoben, im Modell noch nicht genutzt · "
         "*Gewichtung* = für die Hochrechnung auf die Bevölkerung · *Datenqualität* / *Filter* = Steuerung und Bereinigung · "
         "*Verknüpfung* = verbindet Datensätze (Teilnahmecode), kein Modellparameter.", "",
         "## Rückverfolgung: Modellparameter → Frage", "",
         "| Modellparameter | Art | Frage(n) im Codebook |", "|---|---|---|"]
    z += [f"| `{p}` | {art} | {md_zelle(fr)} |" for p, art, fr in rueckverfolgung]
    z += ["", "**Bewusst keine Befragungsgrößen** (Einstellungen in `STANDARD_SZENARIO`):", ""]
    z += [f"- `{k}`: {grund}" for k, grund in KEINE_BEFRAGUNGSGROESSE.items()]
    z += [f"- `{k}` (parameter.json): {grund}" for k, grund in KEIN_BEFRAGUNGSPARAMETER.items()]
    z += ["", "## Variablen nach Block", ""]
    for block, g in cb.groupby("block", sort=False):
        z += [f"### {BLOCKNAMEN.get(block, block)}", "",
              "| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in g.itertuples():
            z.append("| " + " | ".join(md_zelle(x) for x in [
                f"`{r.kennung}`", f"`{r.pipeline_variable}`", r.fragetext, r.antwortformat, r.werte,
                r.messniveau, r.konstrukt, r.theorie, r.modellparameter, r.status, r.hinweis]) + " |")
        z.append("")
    (SURVEY / "codebook.md").write_text("\n".join(z) + EXPORT_TEXT, encoding="utf-8")


if __name__ == "__main__":
    main()
