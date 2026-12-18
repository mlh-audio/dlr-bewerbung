"""
Fragebogen vor dem Spiel
========================

Fragt dieselben Variablen ab, die in daten/personen.csv stehen:
  Merkmale:  alter, kinder, auto, erfahrung, vorrat_tage
  PMT-Items: je drei Likert-Items (1–5) für
             - wahrgenommene Schwere („severity“)
             - Selbstwirksamkeit („self-efficacy“)
Beides sind Konstrukte der Protection Motivation Theory (Rogers, 1975; 1983).

ACHTUNG: Die Item-Formulierungen sind für diesen Prototyp selbst geschrieben und
NICHT validiert. In einer echten Studie würde man etablierte Items übernehmen
oder adaptieren und vorab testen (Pretest, kognitive Interviews, Reliabilität).

Zusätzlich: medikamente, heizung_ohne_strom (0/1).

Die Reihenfolge der Items folgt den Spalten in personen.csv
(schwere_1, selbstw_1, schwere_2, …), sodass sich die Konstrukte abwechseln.
Das verringert, dass man einfach „im Block“ gleich antwortet.

Jede Frage ist ein kleines Wörterbuch. Die Oberfläche dazu steht in spiel.py.
"""

LIKERT_ENDEN = ("stimme gar nicht zu", "stimme voll zu")

FRAGEN = [
    {"spalte": "alter", "typ": "zahl", "min": 18, "max": 99, "dezimal": False,
     "text": "Wie alt bist du (in Jahren)?"},
    {"spalte": "kinder", "typ": "janein",
     "text": "Leben Kinder in deinem Haushalt?"},
    {"spalte": "auto", "typ": "janein",
     "text": "Hat dein Haushalt ein Auto?"},
    {"spalte": "erfahrung", "typ": "janein",
     "text": "Hast du schon einmal einen Stromausfall erlebt, der länger als 24 Stunden dauerte?"},
    {"spalte": "vorrat_tage", "typ": "zahl", "min": 0, "max": 21, "dezimal": True,
     "text": "Für wie viele Tage hättest du zu Hause genug Lebensmittel, die man ohne "
             "Strom essen kann (ohne Kühlschrank und Herd)? (z. B. 2,5)"},
    # Zwei Merkmale für Handlungsdruck (Apotheke/Arzt) und Kälte. Gleiche Namen
    # und Bedeutung wie in der Modellkette (personen.csv, parameter.json).
    {"spalte": "medikamente", "typ": "janein",
     "text": "Braucht jemand in deinem Haushalt regelmäßig Medikamente, die nach wenigen "
             "Tagen ausgehen würden?"},
    {"spalte": "heizung_ohne_strom", "typ": "janein",
     "text": "Hast du eine Heizmöglichkeit, die ohne Strom funktioniert "
             "(z. B. Kamin- oder Holzofen)?"},
    # --- PMT-Items, Likert 1–5 -------------------------------------------------
    {"spalte": "schwere_1", "typ": "likert",
     "text": "Ein Stromausfall von drei Tagen wäre für meinen Haushalt eine ernste Bedrohung."},
    {"spalte": "selbstw_1", "typ": "likert",
     "text": "Ich traue mir zu, drei Tage ohne Strom gut zurechtzukommen."},
    {"spalte": "schwere_2", "typ": "likert",
     "text": "Ohne Strom über mehrere Tage käme ich in ernste Schwierigkeiten "
             "(Wärme, Essen, Medikamente)."},
    {"spalte": "selbstw_2", "typ": "likert",
     "text": "Ich weiß, was ich bei einem langen Stromausfall tun muss."},
    {"spalte": "schwere_3", "typ": "likert",
     "text": "Die Folgen eines langen Stromausfalls wären für mich schwerwiegend."},
    {"spalte": "selbstw_3", "typ": "likert",
     "text": "Auch wenn Geschäfte geschlossen sind, kann ich meinen Haushalt eine Weile selbst versorgen."},
]


def pruefe_zahl(frage, eingabe):
    """Wandelt die Texteingabe in eine Zahl um. Gibt (wert, fehlertext) zurück."""
    roh = eingabe.strip().replace(",", ".")
    if not roh:
        return None, "Bitte eine Zahl eingeben."
    try:
        wert = float(roh)
    except ValueError:
        return None, "Das ist keine Zahl."
    if not frage["dezimal"] and wert != int(wert):
        return None, "Bitte eine ganze Zahl eingeben."
    if not (frage["min"] <= wert <= frage["max"]):
        return None, f"Bitte einen Wert zwischen {frage['min']} und {frage['max']} eingeben."
    # Gleiche Genauigkeit wie in personen.csv: Alter ganzzahlig, Vorrat 1 Nachkommastelle
    return (round(wert, 1) if frage["dezimal"] else int(wert)), ""


# ---------------------------------------------------------------------------
# Seit der Kopplung mit dem Online-Survey (Teilnahmecode, siehe teilnahmecode.py)
# fragt das Spiel NUR noch, was es für den Spielablauf braucht. Alle anderen
# Personenmerkmale (PMT, PADM, Warnkanäle, Vertrauen …) kommen aus dem Survey.
# Die Liste FRAGEN oben (alte Kurzform mit PMT-Items) wird nicht mehr verwendet und
# bleibt nur zur Dokumentation stehen.
# Die Spielangaben landen in sitzung_<id>_setup.csv und dienen in der Auswertung
# als Plausibilitätsabgleich mit den Survey-Antworten (z. B. Auto ja/nein).
# ---------------------------------------------------------------------------
# Startausstattung nach der BBK-Checkliste (seit Logik-Check 17.12.2026): Radio ohne
# Steckdose (gleiche Spalte wie WK01_04 im Survey), Bargeld und Trinkwasser.
FRAGEN += [
    {"spalte": "kanal_batterieradio", "typ": "janein",
     "text": "Hast du ein Radio, das ohne Steckdose funktioniert (Batterie, Kurbel, Solar, Autoradio)?"},
    # Gleiche Klassen wie VO02 im Survey; bargeld_euro = Klassenmitte (variablen_pmt_padm.md)
    {"spalte": "bargeld", "typ": "auswahl",
     "optionen": [("unter 50 €", 1), ("50–150 €", 2), ("150–300 €", 3), ("über 300 €", 4)],
     "text": "Wie viel Bargeld hast du ungefähr zu Hause?"},
    {"spalte": "wasser_tage", "typ": "zahl", "min": 0, "max": 21, "dezimal": True,
     "text": "Für wie viele Tage hättest du Trinkwasser in Flaschen oder Kanistern "
             "(etwa 2 Liter pro Person und Tag)?"},
]
# Nachtrag 10: Hausapotheke (löst leichte Akutfälle zur Hälfte) und Powerbank (eine Ladung)
FRAGEN += [
    {"spalte": "vorsorge_hausapotheke", "typ": "janein",
     "text": "Hast du eine Hausapotheke mit Fiebermittel, Schmerzmittel und Verbandszeug?"},
    {"spalte": "vorsorge_powerbank", "typ": "janein",
     "text": "Hast du eine geladene Powerbank für dein Handy?"},
]
SPALTEN_SETUP = ["kinder", "auto", "vorrat_tage", "medikamente", "heizung_ohne_strom",
                 "kanal_batterieradio", "bargeld", "wasser_tage", "vorsorge_hausapotheke",
                 "vorsorge_powerbank"]
BARGELD_KLASSENMITTE = {1: 25, 2: 100, 3: 225, 4: 400}   # Euro, wie bargeld_euro im Survey
FRAGEN_SPIEL = [f for sp in SPALTEN_SETUP for f in FRAGEN if f["spalte"] == sp]
