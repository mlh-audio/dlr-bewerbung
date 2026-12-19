"""
Der Fragebogen aus survey/fragebogen.md als Datenstruktur
=========================================================

Diese Datei ist die maschinenlesbare Fassung von fragebogen.md. Sie enthält KEINE
SoSci-spezifische Syntax (kein XML), sondern nur:
  - RUBRIKEN:  welche Fragen es gibt (Kennung, Typ, Text, Items, Antwortoptionen)
  - SEITEN:    in welcher Reihenfolge sie im Fragebogen erscheinen (+ PHP-Code)

survey/sosci_hochladen.py macht daraus die SoSci-Projektdatei (XML).
Wer eine Frage ändern will, ändert sie hier UND in fragebogen.md/codebook.csv.

Fragetypen (Namen wie in der SoSci-API):
  select   Einfachauswahl (Radiobuttons)
  scale    Skala mit beschrifteten Endpunkten/Stufen, ein Item pro Zeile (Likert)
  selscale Auswahl-Matrix: pro Item (Zeile) eine Auswahl aus denselben Optionen
  text     offene Texteingabe (Zahl über "zeichensatz")
  random   Zufallsgenerator (versteckt)
  intern   interne Variable (versteckt, wird per PHP mit put() gefüllt)
  textbaustein (kein SoSci-Fragetyp) = reiner Text auf einer Seite

Demo-Hinweis: Auf Marvins Wunsch (17.12.2026) steht im Fragebogen selbst kein
DEMO-Banner mehr (MIT_DEMO_HINWEIS = False). Dass es eine Demonstration ohne echte
Erhebung ist, steht in README/fragebogen.md und im Datenschutztext.
"""

MIT_DEMO_HINWEIS = False   # True: roter Hinweiskasten auf jeder Seite

DEMO_HINWEIS = ("<div style='border:2px solid #c00;padding:6px;margin-bottom:12px'>"
                "<b>DEMO – keine echte Erhebung.</b> Dieser Fragebogen zeigt den Aufbau einer geplanten Studie "
                "(Portfolio-Projekt). Antworten werden nicht ausgewertet. Bitte keine persönlichen Daten eingeben.</div>")

LIKERT = ["stimme überhaupt nicht zu", "stimme eher nicht zu", "teils/teils",
          "stimme eher zu", "stimme voll und ganz zu"]
WEISS_NICHT = "weiß nicht"
JA_NEIN = ["ja", "nein"]   # als 2-stufige Skala: SoSci-Wert 1 = ja, 2 = nein (Umkodierung im Codebook)

# ---------------------------------------------------------------------------
# Stand 17.12.2026 (PMT vollständig + PADM, Methodik-Review umgesetzt)
#   - Kern-Vignetten fragen nach ZEITRÄUMEN statt "in der Stunde danach"
#     (diskretes Hazardmodell, siehe survey/methodik_review.md, Abschnitt 3.2)
#   - pro Zeitraum eine eigene Einfachauswahl (VH01-VH15) statt 5x6-Matrix:
#     auf dem Smartphone untereinander bedienbar (Review 3.9)
#   - neue Vignettenfaktoren Warnkanal (4) und Umweltreiz (2), PADM
#   - neue PMT-Skalen BE (Belohnungen), FU (Furcht); VU/RE/RC umformuliert
#   - neue PADM-Fragen WK, BA, VS, AK, IS, IQ und Förderer/Hindernisse MA09-MA11
#   - Gesundheitsfragen nur mit ausdrücklicher Einwilligung EI02 (Art. 9 DSGVO)
# ---------------------------------------------------------------------------

# Antwortoptionen der Zeiträume (Codes 0-6 laut Codebook = SoSci-Wert - 1).
AKTIONEN = ["Ich bleibe zu Hause.",
            "Ich gehe/fahre einkaufen (Lebensmittel, Wasser, Batterien …).",
            "Ich fahre tanken.",
            "Ich gehe zur Apotheke oder zu einer Ärztin / einem Arzt.",
            "Ich gehe zu einer Anlaufstelle (Notfall-Infopunkt, Wärmestube, Notruf absetzen).",
            "Ich verlasse das Gebiet und fahre zu Verwandten oder Freunden außerhalb.",
            "Ich gehe aus einem anderen Grund los."]

# Zeiträume der Kern-Vignetten: (Beschriftung, Ende in Stunden, Länge in Stunden)
ZEITRAEUME = [("In den ersten 3 Stunden (bis etwa 10 Uhr)", 3, 3),
              ("Nach 3 bis 12 Stunden (bis etwa 19 Uhr am Abend)", 12, 9),
              ("In der Nacht und am nächsten Morgen (12 bis 24 Stunden)", 24, 12),
              ("Am zweiten Tag (24 bis 48 Stunden)", 48, 24),
              ("Am dritten Tag (48 bis 72 Stunden)", 72, 24)]

# Gesamtreaktion je Vignette (RK01-RK03). Codes 1-5 -> reaktion / reaktion_detail
REAKTIONEN = ["Ich würde gezielt das Nötige tun: gut versorgt zu Hause bleiben oder gezielt besorgen, was fehlt.",
              "Ich würde zuerst weitere Informationen suchen, bevor ich etwas unternehme.",
              "Ich würde erst einmal abwarten, wie sich die Lage entwickelt.",
              "Ich würde so viel wie möglich besorgen, solange es noch etwas gibt.",
              "Ich würde versuchen, nicht weiter daran zu denken."]

# Vignettenfaktoren. Typ 1-32: warnkanal = (typ-1)//8, umwelt = ((typ-1)//4)%2, nachbarn = (typ-1)%4
# Inhalt der Warnung ist in allen Kanälen gleich, nur der Weg ändert sich.
# Warninhalt (Review 3, L5, 17.12.2026): Dauer UND Handlungsempfehlung, wie der Warntext im Spiel
# (game/szenario.py). Vorher nur die Dauer; damit wirkte die Warnung in Survey und Spiel unterschiedlich.
WARNINHALT = ("„Der Stromausfall wird voraussichtlich mehrere Tage dauern. "
              "Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“")
WARNKANAL = {0: "Es gibt bisher keine offizielle Warnung oder Information.",
             1: "Auf Ihrem Handy erscheint eine offizielle Warnmeldung (Warn-App bzw. Warnung direkt aufs Handy): "
                + WARNINHALT,
             2: "Die Sirenen heulen (auf- und abschwellender Heulton). Im Radio kommt daraufhin eine offizielle Durchsage: "
                + WARNINHALT,
             3: "Ein Nachbar erzählt Ihnen, er habe gehört, der Stromausfall werde mehrere Tage dauern. "
                "Eine offizielle Warnung haben Sie selbst nicht erhalten."}
# Umweltreiz (Review 2, 17.12.2026): bedeutet NUR noch „Geschäfte/Tankstelle wegen des Ausfalls
# geschlossen“, genau wie umwelt im ABM. Die Dunkelheit (Straßenbeleuchtung aus) gilt in jedem
# Ausfall und steht deshalb im gemeinsamen Vignettentext, nicht im Faktor.
# Review 3 (L1, L12): Nur wenige Geschäfte haben Notstrom; umwelt = 1 heißt wie im ABM
# „geschlossen ODER leer gekauft“ (ABM: stromfaktor < 0,5 oder ausverkauft).
UMWELT = {0: "Ein Supermarkt, eine Apotheke und eine Tankstelle in Ihrer Nähe haben mit Notstrom geöffnet.",
          1: "Die Tankstelle an der Ecke und die Geschäfte in Ihrer Nähe haben geschlossen oder sind schon leer gekauft."}
NACHBARN = {0: "Auf Ihrer Straße ist bisher kaum jemand unterwegs.",
            1: "Soweit Sie es mitbekommen, ist etwa ein Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.",
            2: "Soweit Sie es mitbekommen, ist etwa die Hälfte Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.",
            3: "Soweit Sie es mitbekommen, sind etwa drei Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen."}
# Review 3 (N1, N4): Das Netz fällt schon im Grundszenario gestuft aus. netz = 0 entspricht dem
# Grundszenario nach 24 h (Rumpfnetz, etwa 10 % der Standorte), netz = 1 dem ABM-Schalter netzausfall_ab.
NETZ = {0: "Das Handynetz ist nur noch stellenweise erreichbar; mit Glück kommt eine Nachricht durch.",
        1: "Seit einigen Stunden gibt es gar kein Handynetz mehr: keine Anrufe, keine Nachrichten, kein Internet."}
# Compound: Warnweg hängt vom Netz ab (Review 3.4: keine Warn-App bei Netzausfall)
WARNWEG_COMPOUND = {0: "Die Behörden haben eine offizielle Warnung über Warn-App (soweit das Netz reicht), Radio und Lautsprecherwagen herausgegeben.",
                    1: "Die Behörden haben eine offizielle Warnung über Radio und Lautsprecherwagen herausgegeben."}
# Wetter und Uhrzeit kommen aus der gemeinsamen Szenariodatei daten/szenario.json (seit
# 17.12.2026, Review 3): ABM, Spiel, Karte, Web und Fragebogen nutzen dieselben Werte.
import json as _json
from pathlib import Path as _Path
SZENARIO = _json.loads((_Path(__file__).resolve().parent.parent / "daten" / "szenario.json").read_text(encoding="utf-8"))


def _grad(x):
    """3.0 -> '3', -12.0 -> '−12' (typografisches Minus)."""
    return f"{x:g}".replace("-", "−")


_T, _K = SZENARIO["temperatur"], SZENARIO["kaeltewelle"]
START_UHR = SZENARIO["start_uhr"]
COMPOUND_STUNDE = 24                       # Compound-Vignetten spielen 24 h nach Ausfallbeginn
_frost_uhr = (START_UHR + _K["ab_stunde"]) % 24
_frost_in = _K["ab_stunde"] - COMPOUND_STUNDE   # Stunden bis zum Frost, gesehen vom Compound-Zeitpunkt
assert _frost_in > 0, "Kältewelle beginnt vor dem Compound-Zeitpunkt: Text in KAELTE[1] anpassen"
KAELTE = {0: f"Draußen ist es kalt, wie im Januar üblich: tags um {_grad(_T['aussen_tag'])} °C, "
             f"nachts um {_grad(_T['aussen_nacht'])} °C.",
          1: f"Der Wetterdienst kündigt für heute ab etwa {_frost_uhr} Uhr strengen Frost an, nachts bis "
             f"{_grad(_K['aussen_nacht'])} °C. Ohne Heizung wird Ihre Wohnung dann noch schneller auskühlen."}


def frage(kennung, typ, text, items=None, optionen=None, **extra):
    """Hilfsfunktion: eine Frage als dict. items = Liste von Item-Texten (Zeilen),
    optionen = Antwortoptionen (bei select/selscale) bzw. Skalenstufen (bei scale)."""
    return {"kennung": kennung, "typ": typ, "text": text, "items": items or [],
            "optionen": optionen or [], **extra}


def ja_nein(kennung, text, drittes=None):
    opt = ["ja", "nein"] + ([drittes] if drittes else [])
    return frage(kennung, "select", text, optionen=opt)


def likert(kennung, items, weiss_nicht=False, text="Wie sehr stimmen Sie den folgenden Aussagen zu?"):
    return frage(kennung, "scale", text, items=items, optionen=LIKERT, weiss_nicht=weiss_nicht, rotation=True)


# ---------------------------------------------------------------------------
# Rubriken = Fragenkatalog. Schlüssel = 2-stellige Rubrik-Kennung in SoSci.
# ---------------------------------------------------------------------------
RUBRIKEN = {
    "ZS": ("Ernsthaftigkeit zu Beginn", [
        frage("ZS01", "select", "Wie möchten Sie an dieser Befragung teilnehmen?",
              optionen=["Ich möchte ernsthaft teilnehmen.", "Ich möchte mich nur umschauen."])]),
    "EI": ("Einwilligung", [
        frage("EI01", "select", "Ich habe die Informationen gelesen, bin mindestens 18 Jahre alt und bin mit der Teilnahme einverstanden.",
              optionen=["Ja, ich nehme teil", "Nein, ich möchte nicht teilnehmen"], pflicht=True),
        frage("EI02", "select", "Einige Fragen betreffen die Gesundheit in Ihrem Haushalt (Medikamente, medizinische Geräte). "
              "Willigen Sie ausdrücklich ein, dass diese Angaben für den beschriebenen Forschungszweck verarbeitet werden?",
              optionen=["Ja, ich willige ausdrücklich ein.", "Nein, diese Fragen möchte ich überspringen."])]),
    "MA": ("Merkmale Person/Haushalt", [
        frage("MA01", "text", "Wie alt sind Sie?", items=["Jahre"], zeichensatz="number", min=18, max=110),
        frage("MA02", "text", "Wie viele Personen leben – Sie eingeschlossen – in Ihrem Haushalt?", items=["Personen"], zeichensatz="number", min=1, max=20),
        ja_nein("MA03", "Leben Kinder unter 14 Jahren in Ihrem Haushalt?", "keine Angabe"),
        ja_nein("MA04", "Steht Ihrem Haushalt ein Auto zur Verfügung, das Sie bei Bedarf nutzen können?"),
        frage("MA05", "select", "Welchem Geschlecht ordnen Sie sich zu?", optionen=["weiblich", "männlich", "divers", "keine Angabe"]),
        frage("MA06", "select", "Welchen höchsten allgemeinbildenden Schulabschluss haben Sie?",
              optionen=["noch Schülerin/Schüler", "ohne allgemeinbildenden Schulabschluss", "Haupt-(Volks-)schulabschluss",
                        "Abschluss der Polytechnischen Oberschule", "Realschul- oder gleichwertiger Abschluss",
                        "Fachhochschulreife", "Allgemeine oder fachgebundene Hochschulreife (Abitur)",
                        "anderer Schulabschluss", "keine Angabe"]),
        frage("MA07", "text", "Wie lauten die ersten beiden Ziffern Ihrer Postleitzahl?", items=["PLZ (2 Ziffern)"], zeichensatz="digits", min=2, max=2),
        frage("MA08", "select", "In was für einem Gebäude wohnen Sie?",
              optionen=["Ein- oder Zweifamilienhaus, Reihenhaus", "Mehrfamilienhaus", "Sonstiges"]),
        frage("MA09", "select", "Können Sie ohne fremde Hilfe etwa einen Kilometer zu Fuß gehen und dabei Einkäufe tragen?",
              optionen=["ja, ohne Schwierigkeiten", "ja, aber mit Schwierigkeiten", "nein"]),
        ja_nein("MA10", "Nutzen Sie im Alltag regelmäßig (mindestens einmal pro Woche) Bus oder Bahn?"),
        ja_nein("MA11", "Kümmern Sie sich regelmäßig um eine pflege- oder hilfebedürftige Person (im Haushalt oder außerhalb)?", "keine Angabe"),
        frage("MA12", "text", "In welchem Stockwerk liegt Ihre Wohnung? (Erdgeschoss = 0)", items=["Stockwerk"], zeichensatz="number", min=0, max=60),
    ]),
    "MB": ("Erfahrung, Vorsorge und Abhängigkeit von Strom", [
        ja_nein("MB01", "Haben Sie schon einmal einen Stromausfall erlebt, der länger als 24 Stunden gedauert hat?", "weiß nicht"),
        frage("MB02", "text", "Stellen Sie sich vor, Sie könnten ab heute nicht mehr einkaufen. Wie viele Tage käme Ihr Haushalt mit den Lebensmitteln aus, die Sie gerade zu Hause haben? (Trinkwasser fragen wir gleich gesondert.)",
              items=["Tage"], zeichensatz="decimal", min=0, max=60),
        frage("MB03", "text", "Und wie viele dieser Tage kämen Sie aus, wenn Sie keinen Strom hätten (also ohne Kühlschrank, Herd und Mikrowelle)?",
              items=["Tage"], zeichensatz="decimal", min=0, max=60),
        ja_nein("MB04", "Ist jemand in Ihrem Haushalt regelmäßig auf Medikamente angewiesen (täglich oder mehrmals pro Woche)?", "keine Angabe"),
        ja_nein("MB06", "Haben Sie in Ihrer Wohnung einen Ofen, der ganz ohne Strom heizt (z. B. Holz-, Kamin- oder Kachelofen)? "
                "Hinweis: Gas- und Ölheizungen brauchen in aller Regel Strom und zählen hier nicht.", "weiß nicht"),
        ja_nein("MB07", "Ist jemand in Ihrem Haushalt auf ein strombetriebenes medizinisches Gerät angewiesen (z. B. Beatmung, Sauerstoff, Heimdialyse)?", "keine Angabe"),
        ja_nein("MB08", "Ist jemand in Ihrem Haushalt auf Medikamente angewiesen, die gekühlt werden müssen (z. B. Insulin)?", "keine Angabe"),
        frage("MB09", "select", "Wie wird Ihre Wohnung hauptsächlich beheizt?",
              optionen=["Gas- oder Ölheizung", "Fernwärme", "Wärmepumpe", "Nachtspeicher- oder andere Elektroheizung",
                        "Holz-, Kamin- oder Kachelofen", "Sonstiges", "weiß nicht"]),
    ]),
    # --- Vorsorge nach BBK-Checkliste (17.12.2026, Review 3 + Wunsch Marvin) ------------
    # Quelle: BBK, „Vorsorgen für Krisen und Katastrophen“ und „Checklisten zur Vorsorge“
    # (www.bbk.bund.de/vorsorge; Auflage/Stand bibliografisch zu prüfen). Geprüft am 17.12.2026:
    # Ziel 10 Tage Selbstversorgung (3 Tage helfen schon), Trinkwasser 2 Liter pro Person und Tag.
    # Wasser getrennt von Lebensmitteln (MB02/MB03), weil das Leitungswasser im ABM gestuft
    # ausfällt. Bargeld in Klassen (heikle Frage, Klassen senken Verweigerung); das Spiel fragt
    # Euro ab, der Abgleich läuft über dieselben Klassengrenzen.
    "VO": ("Vorsorge nach BBK-Checkliste", [
        frage("VO01", "text", "Wie viele Liter Trinkwasser haben Sie gerade zu Hause vorrätig (Flaschen, Kanister; ohne Leitungswasser)?",
              items=["Liter"], zeichensatz="decimal", min=0, max=500),
        frage("VO02", "select", "Wie viel Bargeld haben Sie in Ihrem Haushalt gerade ungefähr zur Verfügung?",
              optionen=["unter 50 €", "50 bis unter 150 €", "150 bis unter 300 €", "300 € oder mehr", "keine Angabe"]),
        frage("VO03", "scale", "Was davon haben Sie zurzeit zu Hause? Bitte geben Sie für jeden Punkt an, ob er auf Sie zutrifft.",
              items=["Taschenlampe mit Ersatzbatterien",
                     "Kerzen und Feuerzeug oder Streichhölzer",
                     "eine aufgeladene Powerbank",
                     "eine Kochgelegenheit ohne Strom mit Brennstoff (z. B. Campingkocher, Gasgrill)",
                     "warme Decken oder Schlafsäcke für alle im Haushalt",
                     "eine Hausapotheke (z. B. Schmerzmittel, Verbandsmaterial, Fieberthermometer)",
                     "Toilettenpapier und stabile Müllbeutel (als Notfall-Toilette)",
                     "eine Liste wichtiger Telefonnummern auf Papier",
                     "Behälter, um Wasser zum Waschen oder Spülen aufzubewahren"],
              optionen=JA_NEIN),
        # seit 17.12.2026 (Kettenprüfung B15): Tagesklassen statt ja/nein, weil das ABM mit Tagen rechnet
        frage("VO04", "select", "Für wie viele Tage reicht Ihr Vorrat an den Medikamenten, die in Ihrem Haushalt regelmäßig gebraucht werden?",
              optionen=["weniger als 3 Tage", "3 bis 6 Tage", "7 Tage oder länger", "keine Angabe"]),
    ]),
    # --- PMT: Bedrohungseinschätzung -------------------------------------
    "SW": ("PMT Schweregrad", [likert("SW01", [
        "Ein mehrtägiger Stromausfall hätte für meinen Haushalt schwerwiegende Folgen.",
        "Ohne Strom wäre die Versorgung meines Haushalts mit dem Nötigsten zum Essen und Trinken nach wenigen Tagen ernsthaft gefährdet.",
        "Ein dreitägiger Stromausfall hätte ernste gesundheitliche Folgen für jemanden in meinem Haushalt."])]),
    "VU": ("PMT Verwundbarkeit", [likert("VU01", [
        "Es ist wahrscheinlich, dass meine Region in den nächsten zehn Jahren von einem mehrtägigen Stromausfall betroffen ist.",
        "Ich halte es für realistisch, dass ich selbst einmal einen mehrtägigen Stromausfall erlebe.",
        "Mein Wohnort wäre bei einem großflächigen Stromausfall wahrscheinlich mehrere Tage ohne Strom."], weiss_nicht=True)]),
    "BE": ("PMT Belohnungen des Nichtstuns", [likert("BE01", [
        "Nicht an einen möglichen Stromausfall zu denken, gibt mir ein ruhigeres Gefühl.",
        "Bei einem Stromausfall einfach abzuwarten, erspart mir Mühe und Aufregung.",
        "Abzuwarten hat den Vorteil, dass ich mir den Weg spare, falls der Strom bald wiederkommt."])]),
    "FU": ("PMT Furcht", [likert("FU01", [
        "Der Gedanke an einen mehrtägigen Stromausfall macht mir Angst.",
        "Ein mehrtägiger Stromausfall würde mich sehr beunruhigen.",
        "Wenn ich mir einen mehrtägigen Stromausfall vorstelle, werde ich nervös."])]),
    "AC": ("Aufmerksamkeitschecks", [
        frage("AC01", "scale", "Und noch eine Aussage:", items=[
            "Damit wir sehen, dass Sie aufmerksam lesen: Bitte wählen Sie bei dieser Aussage „stimme eher nicht zu“."], optionen=LIKERT),
        frage("AC02", "select", "Denken Sie an die letzte Situation, die Sie eben gelesen haben: Gab es dort eine offizielle Warnung?",
              optionen=["ja", "nein", "weiß ich nicht mehr"])]),
    # --- PMT: Bewältigungseinschätzung -----------------------------------
    "RE": ("PMT Handlungswirksamkeit", [likert("RE01", [
        "Wenn ich mich während eines Stromausfalls rechtzeitig mit dem Nötigsten versorge, schützt das meinen Haushalt wirksam.",
        "Wer sich während eines Stromausfalls selbst versorgt, kommt besser durch die Krise als jemand, der auf Hilfe wartet.",
        "Selbst vorzusorgen verringert die Folgen eines Stromausfalls für meinen Haushalt deutlich."])]),
    "SE": ("PMT Selbstwirksamkeit", [likert("SE01", [
        "Ich traue mir zu, während eines mehrtägigen Stromausfalls das Nötigste zum Essen und Trinken außer Haus zu besorgen.",
        "Ich wüsste, wo in meiner Umgebung ich mich während eines Stromausfalls versorgen könnte.",
        "Ich könnte nötige Besorgungen auch ohne Handy und ohne Kartenzahlung erledigen."])]),
    "RC": ("PMT Handlungskosten", [likert("RC01", [
        "Während eines Stromausfalls loszugehen, wäre für mich mit großem Aufwand verbunden.",
        "Unterwegs zu sein wäre während eines Stromausfalls für mich gefährlich (z. B. Dunkelheit, Verkehr ohne Ampeln).",
        "Lange Wartezeiten vor Geschäften oder Apotheken wären für mich eine große Belastung."])]),
    # --- PADM ------------------------------------------------------------
    "WK": ("PADM Warnkanäle", [frage("WK01", "scale", "Über welche Wege könnten Sie heute eine Warnung erhalten? Bitte geben Sie für jeden Weg an, ob er auf Sie zutrifft.",
        items=["Ich habe eine Warn-App auf dem Handy (z. B. NINA, KATWARN).",
               "Ich habe schon einmal eine Warnung direkt aufs Handy bekommen, ohne App (Cell Broadcast, z. B. am Warntag).",
               "Ich höre regelmäßig Radio.",
               "Ich habe ein Radio, das ohne Steckdose funktioniert (Batterie, Kurbel, Solar; Autoradio zählt hier nicht).",
               "In meiner Wohnung kann ich eine Sirene hören.",
               "Nachbarn würden mir Bescheid sagen.",
               "Ich verfolge Nachrichten in sozialen Medien (z. B. Facebook, Instagram, WhatsApp-Gruppen).",
               # seit 17.12.2026 (Kettenprüfung B6): Autoradio getrennt vom Batterieradio
               "Ich habe Zugang zu einem Auto mit Radio, in dem ich bei einem Stromausfall Nachrichten hören könnte."],
        optionen=JA_NEIN, weiss_nicht=True)]),
    "BA": ("PADM Beachten", [likert("BA01", [
        "Wenn ich eine offizielle Warnung erhalte, lese oder höre ich sie vollständig.",
        "Unter vielen Meldungen und Nachrichten fallen mir offizielle Warnungen sofort auf.",
        "Wenn eine offizielle Warnung kommt, achte ich sofort darauf, auch wenn ich gerade beschäftigt bin."])]),
    "VS": ("PADM Verstehen", [likert("VS01", [
        "Ich weiß, was die Sirenensignale in Deutschland bedeuten.",
        "Wenn ich eine offizielle Warnung zu einem Stromausfall erhalte, weiß ich, was ich tun soll.",
        "Offizielle Warnungen sind für mich verständlich formuliert."])]),
    "AK": ("PADM Wahrnehmung der Akteure", [likert("AK01", [
        "Den Behörden (z. B. Stadt, Kreis, Katastrophenschutz) vertraue ich in einer Krise.",
        "Die Behörden wissen in einer solchen Krise, was zu tun ist.",
        "Feuerwehr und THW vertraue ich in einer Krise.",
        "Feuerwehr und THW wissen in einer solchen Krise, was zu tun ist.",
        "Den Medien (Radio, Fernsehen, Zeitungen) vertraue ich in einer Krise.",
        "Die Medien informieren in einer solchen Krise sachkundig.",
        "Für den Schutz der Bevölkerung in einer solchen Krise sehe ich vor allem die Behörden in der Verantwortung."],
        text="Wie sehr stimmen Sie den folgenden Aussagen über eine Krise wie einen mehrtägigen Stromausfall zu?")]),
    # IS01 seit Review 2 mit drei Items (vorher Einzelitem ohne Reliabilität)
    "IS": ("PADM Informationssuche", [likert("IS01", [
        "Wenn ich eine offizielle Warnung erhalte, suche ich zuerst nach weiteren Informationen, bevor ich etwas unternehme.",
        "Bevor ich mich nach einer Warnung für etwas entscheide, frage ich andere (z. B. Familie, Nachbarn), wie sie die Lage einschätzen.",
        "Nach einer offiziellen Warnung prüfe ich, ob andere Quellen (z. B. Radio, Internet) dasselbe melden."])]),
    "IQ": ("PADM Informationsquellen", [frage("IQ01", "scale", "Wo würden Sie während eines Stromausfalls nach weiteren Informationen suchen? Bitte geben Sie für jede Quelle an, ob Sie sie nutzen würden.",
        items=["Radio", "Handy oder Internet (soweit verfügbar)", "Nachbarn, Bekannte", "Anlaufstelle oder Feuerwehr vor Ort",
               "Aushänge (z. B. am Rathaus oder an Geschäften)"], optionen=JA_NEIN)]),
    # --- Vignetten -------------------------------------------------------
    "VT": ("Zufall Vignetten", [
        frage("VT01", "random", "Kern-Vignetten: 3 von 32 Typen ohne Zurücklegen (4 Warnkanäle x 2 Umweltreize x 4 Nachbarn-Anteile)",
              optionen=[f"Typ {i}" for i in range(1, 33)], ziehen=3),
        frage("VT02", "random", "Compound-Vignetten: 2 von 4 Typen ohne Zurücklegen", optionen=[f"Typ {i}" for i in range(1, 5)], ziehen=2),
        # seit 19.12.2026: eigener Vorrat in HB01 (Split-Ballot, schätzt hilfe_schwelle_tage)
        frage("VT03", "random", "Hilfe-Frage HB01: eigener Vorrat 1 von 3 (1 Tag, 3 Tage, eine Woche)",
              optionen=["1 Tag", "3 Tage", "eine Woche"], ziehen=1)]),
    # VH01-VH05 = Situation 1, VH06-VH10 = Situation 2, VH11-VH15 = Situation 3 (je ein Zeitraum)
    "VH": ("Kern-Vignetten: Zeiträume", [
        frage(f"VH{5 * (s - 1) + t:02d}", "select",
              f"{ZEITRAEUME[t - 1][0]}: Würden Sie in diesem Zeitraum Ihre Wohnung verlassen? Wenn ja, wohin zuerst?",
              optionen=AKTIONEN) for s in (1, 2, 3) for t in range(1, 6)]),
    "RK": ("Kern-Vignetten: Gesamtreaktion", [
        frage(f"RK0{s}", "select", "Welche Aussage beschreibt am besten, wie Sie in dieser Situation insgesamt reagieren würden?",
              optionen=REAKTIONEN) for s in (1, 2, 3)]),
    "KH": ("Compound-Vignetten", [q for s in (1, 2) for q in [
        frage(f"KH0{s}", "select", "Würden Sie in den nächsten 24 Stunden Ihre Wohnung verlassen? Wenn ja, wohin zuerst?", optionen=AKTIONEN),
        frage(f"KS0{s}", "scale", "Wie bedrohlich wäre diese Situation für Sie?", items=["Diese Situation wäre für mich …"],
              optionen=["überhaupt nicht bedrohlich", "wenig bedrohlich", "mittel", "ziemlich bedrohlich", "sehr bedrohlich"]),
        frage(f"KI0{s}", "select", "Angenommen, die Behörden geben in dieser Situation eine neue Warnung heraus. Wie würden Sie am ehesten davon erfahren?",
              optionen=["Handy (Warn-App, Nachrichten)", "Radio", "Nachbarn / Bekannte", "Lautsprecherwagen, Aushang, Feuerwehr", "gar nicht"]),
        frage(f"KN0{s}", "select", "Angenommen, Sie müssten in dieser Situation einen Notruf absetzen (z. B. Rettungsdienst). Wohin würden Sie gehen?",
              optionen=["Anlaufstelle / Notfall-Infopunkt", "Feuer- oder Polizeiwache", "Nachbarn mit Festnetz oder Funk",
                        "direkt ins Krankenhaus / zur Arztpraxis", "ich wüsste es nicht"], filter="netz"),
        frage(f"KA0{s}", "select", "Angenommen, Sie oder jemand in Ihrem Haushalt bräuchte in dieser Situation ein Rezept oder ärztlichen Rat. Was würden Sie tun?",
              optionen=["sofort persönlich zur Apotheke oder Praxis gehen", "persönlich hingehen, aber erst wenn es dringend wird",
                        "abwarten", "auf anderem Weg Hilfe suchen (z. B. Nachbarn, Anlaufstelle)", "weiß nicht"], filter="netz"),
        frage(f"KT0{s}", "text", "Wie viele Tage würden Ihre Vorräte in dieser Situation noch reichen?", items=["Tage"],
              zeichensatz="decimal", min=0, max=60),
        frage(f"KW0{s}", "select", "Ihre Wohnung kühlt immer weiter aus. Was würden Sie als Erstes tun, um sich warm zu halten?",
              optionen=["zu Hause bleiben (Decken, warme Kleidung)", "zu einer Wärmestube / Anlaufstelle gehen",
                        "zu Verwandten oder Freunden außerhalb fahren", "zu Nachbarn mit Ofen oder Kamin gehen", "weiß nicht"],
              filter="kaelte")]]),
    "AV": ("Verhalten unterwegs und danach", [
        frage("AV01", "select", "Vor dem Geschäft steht eine lange Schlange. Wie lange würden Sie höchstens warten, bevor Sie aufgeben?",
              optionen=["unter 30 Minuten", "30–60 Minuten", "1–2 Stunden", "2–4 Stunden", "4–6 Stunden", "mehr als 6 Stunden"]),
        frage("AV02", "select", "Wenn Sie aufgeben und ohne Einkauf nach Hause gehen: Wann würden Sie es frühestens erneut versuchen?",
              optionen=["in 1–2 Stunden", "in 3–6 Stunden", "am nächsten Tag", "gar nicht mehr"]),
        frage("AV03", "text", "Wenn Sie erfolgreich einkaufen können und es keine Mengenbegrenzung gibt: Für wie viele Tage würden Sie einkaufen?",
              items=["Tage"], zeichensatz="number", min=0, max=30),
        frage("AV04", "select", "Nachdem Sie sich erfolgreich versorgt haben: Wann würden Sie frühestens wieder losgehen, wenn der Strom weiter fehlt?",
              optionen=["am selben Tag", "am nächsten Tag", "nach 2 Tagen", "erst wenn die Vorräte zur Neige gehen"]),
        frage("AV05", "select", "Ihre Vorräte sind vollständig aufgebraucht und der Strom ist weiter weg. Wie schnell würden Sie losgehen?",
              optionen=["in der nächsten Stunde", "innerhalb von 3 Stunden", "innerhalb von 6 Stunden", "innerhalb von 12 Stunden", "später oder gar nicht"]),
        frage("AV07", "select", "Angenommen, Sie würden mit dem Auto zu Verwandten oder Freunden außerhalb der Region fahren: Würden Sie vor der Abfahrt tanken?",
              optionen=["ja", "nein, der Tank reicht", "weiß nicht"], filter="auto"),
        frage("AV08", "select", "Wenn vor dem Geschäft eine lange Schlange steht: Würden Sie es zuerst in einem anderen Geschäft versuchen?",
              optionen=["ja", "nein", "weiß nicht"]),
    ]),
    # Akutfall (Kettenprüfung B16, 17.12.2026): Ereignis wie im ABM (akute Erkrankung, nachts,
    # kein Netz). Antworten wie KN01 plus „zu Hause behandeln und bis morgen warten“, weil
    # das ABM genau diese Abwägung (Hausapotheke, Nachtfaktor) mit gesetzten Werten rechnet.
    "NF": ("Akutfall", [
        frage("NF01", "select", "Was würden Sie in dieser Situation als Erstes tun?",
              optionen=["sofort zur Notfall-Anlaufstelle gehen, um Hilfe zu holen oder einen Notruf abzusetzen",
                        "sofort zur Feuer- oder Polizeiwache gehen",
                        "sofort zu Nachbarn mit Festnetz oder Funkgerät gehen",
                        "sofort selbst ins Krankenhaus oder zum ärztlichen Notdienst fahren oder gehen",
                        "zu Hause mit Hausmitteln oder Medikamenten behandeln und bis zum Morgen abwarten",
                        "weiß nicht"])]),
    # Kenntnis der Anlaufstelle (Kettenprüfung K13): im ABM entscheidet „kennt Leuchtturm“, ob
    # jemand ohne Warnung zur Anlaufstelle geht. Bisher nur über IQ01_04 (Infoquelle) genähert.
    # Steht NACH den Vignetten, damit die Frage nicht auf die Anlaufstelle aufmerksam macht.
    "AS": ("Kenntnis Anlaufstelle", [
        frage("AS01", "select", "In vielen Städten gibt es bei einem längeren Stromausfall Notfall-Anlaufstellen, oft am Feuerwehrhaus "
              "(z. B. „Katastrophenschutz-Leuchttürme“). Dort kann man Hilfe holen, einen Notruf absetzen und Informationen bekommen. "
              "Wissen Sie, wo die nächste Anlaufstelle für Ihre Wohnung ist?",
              optionen=["ja, ich weiß, wo sie ist", "ich habe davon gehört, weiß aber nicht, wo", "nein, davon wusste ich nichts"])]),
    # --- Soziales Netz und Nachbarschaftshilfe (seit 19.12.2026, Marvins Freigabe) ---------
    # Vorschlag und Quellen: survey/vorschlag_nachbarschaftshilfe.md. Anlass: In V2 hängt das
    # Ergebnis stark an der Nachbarschaftshilfe, deren Stärke bisher nur angenommen ist.
    # Kennzeichnung der deutschen Fassungen:
    #   SU01–SU03 OSSS-3 (Kocalevent et al., 2018): ARBEITSÜBERSETZUNG aus dem Englischen; vor dem
    #     Einsatz durch den deutschen Wortlaut der Normierungsstudie ersetzen, sonst gelten die Normen nicht.
    #   LN01 LSNS-6 (Lubben et al., 2006): EIGENE ÜBERSETZUNG; keine offizielle deutsche Fassung
    #     (Website Boston College, 12/2026). Vor dem Einsatz Übersetzung nach TRAPD.
    #   NZ01–NZ03, HB01–HB03: EIGENE ADAPTION in Anlehnung an OSSS-3, LSNS-6 und DEAS; nicht validiert.
    "SU": ("Soziale Unterstützung (OSSS-3, Arbeitsübersetzung)", [
        frage("SU01", "select", "Wie viele Menschen stehen Ihnen so nahe, dass Sie sich auf sie verlassen können, wenn Sie ernste persönliche Probleme haben?",
              optionen=["keine", "1–2", "3–5", "mehr als 5"]),
        frage("SU02", "select", "Wie viel Anteilnahme und Interesse zeigen andere Menschen an dem, was Sie tun?",
              optionen=["keine", "wenig", "weder viel noch wenig", "etwas", "viel"]),
        frage("SU03", "select", "Wie leicht ist es für Sie, praktische Hilfe von Nachbarn zu bekommen, wenn Sie sie brauchen?",
              optionen=["sehr schwierig", "schwierig", "möglich", "leicht", "sehr leicht"])]),
    "LN": ("Soziales Netz (LSNS-6, eigene Übersetzung)", [
        frage("LN01", "scale", "Denken Sie zuerst an Ihre Verwandten (durch Geburt, Heirat, Adoption usw.), dann an Ihre Freunde (auch solche aus der Nachbarschaft).",
              items=["Mit wie vielen Verwandten sehen oder hören Sie sich mindestens einmal im Monat?",
                     "Mit wie vielen Verwandten fühlen Sie sich so wohl, dass Sie mit ihnen über Privates sprechen können?",
                     "Wie vielen Verwandten fühlen Sie sich so nahe, dass Sie sie um Hilfe bitten könnten?",
                     "Mit wie vielen Freunden sehen oder hören Sie sich mindestens einmal im Monat?",
                     "Mit wie vielen Freunden fühlen Sie sich so wohl, dass Sie mit ihnen über Privates sprechen können?",
                     "Wie vielen Freunden fühlen Sie sich so nahe, dass Sie sie um Hilfe bitten könnten?"],
              optionen=["keinem", "einem", "zwei", "drei oder vier", "fünf bis acht", "neun oder mehr"])]),
    "NZ": ("Netz im Stromausfall (eigene Adaption)", [
        frage("NZ01", "select", "Wie viele Ihrer Nachbarinnen und Nachbarn (im Haus oder in der Straße) kennen Sie so gut, dass Sie bei ihnen klingeln und um etwas bitten würden?",
              optionen=["keine", "eine/einen", "zwei", "drei oder vier", "fünf bis acht", "neun oder mehr"]),
        ja_nein("NZ02", "Haben Sie Verwandte oder Freunde außerhalb Ihrer Region, bei denen Sie bei Bedarf mehrere Tage unterkommen könnten?", "weiß nicht"),
        ja_nein("NZ03", "Sind Sie in einer Chat-Gruppe mit Nachbarn aus Ihrem Haus oder Ihrer Straße (z. B. WhatsApp, Signal, nebenan.de)?")]),
    "HB": ("Hilfe im Stromausfall (eigene Adaption)", [
        frage("HB01", "select", "Würden Sie ihr etwas davon abgeben?",
              optionen=["sicher nicht", "eher nicht", "vielleicht", "eher ja", "sicher ja"]),
        frage("HB02", "select", "Gibt es in Ihrer Nähe ältere oder hilfsbedürftige Menschen, bei denen Sie während eines solchen Stromausfalls von sich aus nachsehen würden?",
              optionen=["nein, ich kenne dort niemanden", "nein, eher nicht", "ja, schon am ersten Tag", "ja, aber erst am zweiten Tag oder später"]),
        frage("HB03", "select", "Angenommen, Ihnen selbst gehen am zweiten Tag Wasser und Essen aus. An wen würden Sie sich zuerst wenden?",
              optionen=["an Nachbarn im Haus", "an Nachbarn in der Straße", "an Familie in der Stadt", "an Freunde oder Bekannte in der Stadt",
                        "an die Notfall-Anlaufstelle", "an niemanden, ich komme allein zurecht"])]),
    "SG": ("Serious Game", [
        frage("SG02", "select", "Möchten Sie jetzt das Online-Spiel spielen (ca. 10 Minuten)?", optionen=["ja", "nein"])]),
    # Teilnahmecode (seit 17.12.2026): verknüpft Fragebogen und Spiel. Interne Variable:
    # erscheint nicht als Frage, wird per PHP mit put() gefüllt (siehe PHP_TEILNAHMECODE).
    "TC": ("Teilnahmecode", [
        frage("TC01", "intern", "Teilnahmecode für das Spiel (intern, per PHP erzeugt)", items=["teilnahmecode"])]),
    "ZE": ("Abschluss", [
        frage("ZE01", "select", "Manche Menschen klicken sich nur schnell durch Befragungen. Für unsere Auswertung ist es sehr wichtig zu wissen: Haben Sie die Fragen ernsthaft beantwortet? Ihre Antwort hat keine Nachteile für Sie.",
              optionen=["ja, ernsthaft", "nein, eher nicht"]),
        frage("ZE02", "text", "Möchten Sie uns noch etwas mitteilen (z. B. Unklarheiten bei Fragen)?", items=["Ihre Anmerkungen"], mehrzeilig=True)]),
}

# ---------------------------------------------------------------------------
# Texte (Rubrik "Texte" in SoSci)
# ---------------------------------------------------------------------------
TEXTE = {
    "einleitung": (DEMO_HINWEIS if MIT_DEMO_HINWEIS else "") + """<h2>Herzlich willkommen!</h2>
<p>In dieser Befragung geht es darum, wie Menschen sich verhalten, wenn über mehrere Tage der Strom ausfällt.
Wir möchten verstehen, wann Menschen ihr Zuhause verlassen, um sich zu versorgen, wohin sie dann gehen und wie sie Warnungen erhalten.
Die Ergebnisse fließen in Computermodelle ein, mit denen sich Versorgungsengpässe in Krisen besser planen lassen.</p>
<p>Es gibt keine richtigen oder falschen Antworten. Uns interessiert, was <b>Sie persönlich</b> tun würden.
Die Befragung dauert etwa <b>20 Minuten</b>. Fragen, die Sie nicht beantworten möchten, können Sie überspringen.</p>
<p>Manche Fragen beschreiben einen langen Stromausfall. Wenn Sie das belastet, können Sie die Befragung jederzeit beenden.</p>""",
    "datenschutz": """<h3>Information zum Datenschutz</h3><ul>
<li>Dies ist eine Demonstration ohne Auswertung. Es werden keine Namen, E-Mail- oder IP-Adressen gespeichert.</li>
<li>In einer echten Erhebung stünden hier: Verantwortliche Stelle, Zweck, Rechtsgrundlage (Art. 6 Abs. 1 lit. a DSGVO), Speicherdauer, Ihre Rechte.</li>
<li>Ihre Antworten würden ohne Namen gespeichert (pseudonymisiert). Über einen Teilnahmecode lassen sie sich mit dem Online-Spiel verknüpfen; mit diesem Code könnten Sie auch nach Abschluss die Löschung verlangen.</li>
<li>Einige Fragen betreffen Ihre Gesundheit. Diese Angaben werden nur mit Ihrer ausdrücklichen Einwilligung erhoben (Art. 9 Abs. 2 lit. a DSGVO). Sie können diese Fragen auch überspringen.</li>
<li>Die Teilnahme ist freiwillig. Sie können jederzeit ohne Nachteile abbrechen.</li></ul>""",
    "pmt_intro": "<p>Im Folgenden geht es um Ihre Einschätzungen zu einem <b>Stromausfall, der mehrere Tage dauert und Ihre ganze Region betrifft</b>. "
                 "Bitte geben Sie an, wie sehr Sie den Aussagen zustimmen.</p>",
    "padm_intro": "<p>Nun geht es darum, wie Sie <b>Warnungen</b> erhalten und wie Sie Informationen in einer Krise einschätzen.</p>",
    "vignetten_intro": """<p>Wir beschreiben Ihnen nun <b>drei Situationen</b> während eines Stromausfalls. Die Situationen unterscheiden sich in einigen Details.
Bitte lesen Sie jede Beschreibung genau und überlegen Sie, was <b>Sie</b> tun würden.</p>
<p>Zu jeder Situation fragen wir Sie für <b>fünf Zeiträume</b>, ob Sie in diesem Zeitraum Ihre Wohnung verlassen würden und wohin zuerst.
Bitte beantworten Sie jeden Zeitraum <b>für sich</b>: Stellen Sie sich vor, Sie waren bis zum Beginn dieses Zeitraums noch nicht unterwegs.
Gehen Sie außerdem davon aus, dass Warnung, Lage in Ihrer Straße und Verhalten der Nachbarn so bleiben wie beschrieben. Ohne Heizung kühlt Ihre Wohnung dabei mit jedem Tag weiter aus.</p>""",
    "vignette": """<p style='background:#f4f4f4;padding:10px'><b>Situation %slot% von 3.</b> An einem Werktag im Januar fällt um """ + str(START_UHR) + """ Uhr morgens in Ihrer ganzen Region der Strom aus.
%kaelte0% Licht, Heizung, Kühlschrank und Herd funktionieren nicht; die Wohnung kühlt langsam aus. Draußen ist es noch dunkel, auch die Straßenbeleuchtung ist aus.
Das Handynetz ist überlastet und fällt in den nächsten Stunden nach und nach aus. Geldautomaten funktionieren nicht, Kartenzahlung ist meist nicht möglich.
Noch kommt Wasser aus der Leitung; es kann im Lauf des Stromausfalls ausfallen.<br><br>
<b>%umwelt%</b><br><b>%warnung%</b><br><b>%nachbarn%</b></p>""",
    "compound": """<p style='background:#f4f4f4;padding:10px'><b>Eine weitere Situation.</b> Es ist """ + str((START_UHR + COMPOUND_STUNDE) % 24) + """ Uhr morgens. Der Strom ist in Ihrer Region seit <b>""" + str(COMPOUND_STUNDE) + """ Stunden</b> weg.
Etwa ein Viertel Ihrer Nachbarn ist schon losgegangen, um sich zu versorgen. In vielen Wohnungen kommt kein Wasser mehr aus der Leitung, bei Ihnen läuft es noch schwach.<br><br><b>%warnweg%</b><br><b>%netz%</b><br><b>%kaelte%</b></p>""",
    "annahmen_intro": "<p>Stellen Sie sich wieder vor: Der Strom ist seit einem Tag weg, und Sie sind losgegangen, um einzukaufen.</p>",
    "spielcode": """<p style='border:2px solid #333;padding:10px'>Ihr persönlicher Teilnahmecode lautet: <span style='font-size:1.6em;font-family:monospace;letter-spacing:0.15em'><b>%code%</b></span><br><br>
Starten Sie jetzt das Spiel <b>„72 Stunden ohne Strom“</b> und geben Sie diesen Code ein. So lassen sich Ihre Antworten
und Ihre Entscheidungen im Spiel zusammen auswerten, ohne dass wir Ihren Namen kennen. Bitte notieren Sie den Code
oder machen Sie ein Foto davon.</p>""",
    "ende": (DEMO_HINWEIS if MIT_DEMO_HINWEIS else "") + """<h2>Vielen Dank für Ihre Teilnahme!</h2>
<p>Die Situationen in dieser Befragung waren ausgedacht. Wir haben einzelne Details (Warnung und Warnweg, Verhalten der Nachbarn,
Lage auf der Straße, Handynetz, Frost) zufällig verändert, um herauszufinden, wie stark diese Details Entscheidungen beeinflussen.</p>
<p>Wenn Sie sich auf einen Stromausfall vorbereiten möchten: Das Bundesamt für Bevölkerungsschutz und Katastrophenhilfe (BBK)
veröffentlicht dazu den Ratgeber „Vorsorgen für Krisen und Katastrophen“ mit Checklisten: www.bbk.bund.de/vorsorge</p>
<p>Falls Sie das Thema belastet hat oder Sie Fragen zur Studie haben, erreichen Sie das Projektteam unter: [Kontakt vor dem Einsatz eintragen].</p>""",
    # Neue Textbausteine immer hinten anfügen: Die TX-Nummern ergeben sich aus der Reihenfolge,
    # und im Live-Projekt sind TX01–TX10 schon vergeben.
    "akutfall": """<p style='background:#f4f4f4;padding:10px'><b>Noch eine Situation.</b> Es ist der zweite Abend ohne Strom, 23 Uhr.
%wer% bekommt hohes Fieber, und es geht %ihm% zusehends schlechter. Das Handynetz funktioniert nicht, Sie können also niemanden anrufen.</p>""",
    "netz_intro": "<p>Nun geht es um die Menschen in Ihrem Umfeld: Familie, Freunde und Nachbarn.</p>",
    "hilfe_intro": """<p style='background:#f4f4f4;padding:10px'>Stellen Sie sich noch einmal einen Stromausfall vor, der drei Tage dauert.
Eine ältere Nachbarin, die allein lebt, hat am zweiten Tag kein Trinkwasser mehr und kaum noch etwas zu essen.
Sie selbst haben noch Vorräte für etwa <b>%vorrat%</b>.</p>""",
}


# ---------------------------------------------------------------------------
# Teilnahmecode (Schnittstelle von Thread A, Referenz: game/teilnahmecode.py)
#   6 Zeichen aus einem Alphabet von 32 Zeichen ohne 0/O, 1/I (Verwechslungsgefahr).
#   Zeichen 1-5 zufällig, Zeichen 6 = Prüfziffer A[(1*k1 + 3*k2 + 5*k3 + 7*k4 + 9*k5) mod 32].
#   Die Gewichte sind ungerade und damit teilerfremd zu 32: Jeder einzelne Tippfehler
#   verändert die Prüfsumme und fällt auf.
#   Erzeugt wird der Code auf der Seite mit SG02 (wird beim Weiterklicken gespeichert),
#   angezeigt auf der letzten Seite. Die Abfrage mit preg_match verhindert, dass ein
#   Zurückblättern einen zweiten Code erzeugt.
# ---------------------------------------------------------------------------
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
PHP_TEILNAHMECODE = """$code = (string)value('TC01_01');
if (!preg_match('/^[A-Z2-9]{6}$/', $code)) {   // noch kein Code (leer oder SoSci-Fehlcode wie -9)
  $A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  $code = ''; $s = 0;
  for ($i = 0; $i < 5; $i++) { $k = mt_rand(0, 31); $code .= $A[$k]; $s += (2*$i + 1) * $k; }
  $code .= $A[$s % 32];
  put('TC01_01', $code);
}"""
# Akutfall: mit Kindern (MA03 = ja) betrifft es das Kind, sonst jemanden im Haushalt
PHP_AKUTFALL = """if (value('MA03') == 1) { replace('%wer%', 'Ihr Kind'); replace('%ihm%', 'ihm'); }
else { replace('%wer%', 'Jemand in Ihrem Haushalt'); replace('%ihm%', 'ihm oder ihr'); }
question('{TX:akutfall}');"""
# HB01: Vorrat aus dem Zufallsgenerator VT03 (1 = 1 Tag, 2 = 3 Tage, 3 = eine Woche)
PHP_HILFE = """$v = max(1, (int)value('VT03x01'));  // leer/fehlend -> 1
replace('%vorrat%', array(1 => 'einen Tag', 2 => 'drei Tage', 3 => 'eine Woche')[$v]);
question('{TX:hilfe_intro}');"""
PHP_CODE_ANZEIGEN = """replace('%code%', value('TC01_01'));
question('{TX:spielcode}');"""


# Review 2 (K6): Ohne Auto (MA04 != 1) wird die Option 3 „Ich fahre tanken.“ nicht angezeigt.
# question('VH01', '1,2,4,5,6,7') zeigt nur die genannten Optionen (SoSci-Handbuch, Funktion
# question(), zweiter Parameter = Liste der Items; bei Auswahlfragen sind das die Optionen).
PHP_OPTIONEN_AUTO = ("$optionen = (value('MA04') == 1) ? '1,2,3,4,5,6,7' : '1,2,4,5,6,7';"
                     "  // ohne Auto kein „tanken“ (Review 2, K6)\n")


def _php_vignette(slot):
    """PHP für eine Kern-Vignetten-Seite: gezogenen Typ (1-32) lesen, Textbausteine einsetzen,
    dann Vignettentext, fünf Zeiträume (VH) und die Gesamtreaktion (RK) zeigen."""
    def arr(d):
        return "array(" + ", ".join(f"{k} => '{v}'" for k, v in d.items()) + ")"
    vh = "\n".join(f"question('VH{5 * (slot - 1) + t:02d}', $optionen);" for t in range(1, 6))
    return (PHP_OPTIONEN_AUTO +
            f"$typ = max(1, (int)value('VT01x0{slot}'));  // leer/fehlend (z. B. Direktsprung) -> Typ 1\n"
            f"$k = (int)(($typ - 1) / 8);       // Warnkanal 0-3\n"
            f"$u = ((int)(($typ - 1) / 4)) % 2; // Umweltreiz 0/1\n"
            f"$n = ($typ - 1) % 4;              // Nachbarn-Stufe 0-3\n"
            f"$warnung = {arr(WARNKANAL)};\n$umwelt = {arr(UMWELT)};\n$nachbarn = {arr(NACHBARN)};\n"
            f"replace('%slot%', '{slot}');\n"
            f"replace('%kaelte0%', '{KAELTE[0]}');\n"
            f"replace('%warnung%', $warnung[$k]);\n"
            f"replace('%umwelt%', $umwelt[$u]);\n"
            f"replace('%nachbarn%', $nachbarn[$n]);\n"
            f"question('{{TX:vignette}}');\n{vh}\nquestion('RK0{slot}');")


def _php_compound(slot):
    """PHP für eine Compound-Vignette: Typ 1 Netz ok/kein Frost, 2 Netz ok/Frost,
    3 Netz weg/kein Frost, 4 Netz weg/Frost. KN/KA nur bei Netzausfall, KW nur bei Frost,
    KT in allen Bedingungen (Vergleich Frost vs. kein Frost)."""
    def arr(d):
        return "array(" + ", ".join(f"{k} => '{v}'" for k, v in d.items()) + ")"
    return (PHP_OPTIONEN_AUTO + f"$typ = max(1, (int)value('VT02x0{slot}'));\n$netz = ($typ >= 3) ? 1 : 0;\n$kaelte = ($typ % 2 == 0) ? 1 : 0;\n"
            f"replace('%warnweg%', {arr(WARNWEG_COMPOUND)}[$netz]);\n"
            f"replace('%netz%', {arr(NETZ)}[$netz]);\nreplace('%kaelte%', {arr(KAELTE)}[$kaelte]);\n"
            f"question('{{TX:compound}}');\nquestion('KH0{slot}', $optionen);\nquestion('KS0{slot}');\nquestion('KI0{slot}');\n"
            f"if ($netz == 1) {{ question('KN0{slot}'); question('KA0{slot}'); }}\n"
            f"question('KT0{slot}');\n"
            f"if ($kaelte == 1) {{ question('KW0{slot}'); }}")


# ---------------------------------------------------------------------------
# Seiten: Liste von Einträgen ("text", name) | ("frage", kennung) | ("php", code)
# ---------------------------------------------------------------------------
SEITEN = [
    [("text", "einleitung"), ("frage", "ZS01")],
    [("text", "datenschutz"), ("frage", "EI01"), ("frage", "EI02")],
    [("php", "if (value('EI01') == 2) { goToPage('end'); }"),
     ("frage", "MA01"), ("frage", "MA02"), ("frage", "MA03"), ("frage", "MA04"),
     ("frage", "MA05"), ("frage", "MA06"), ("frage", "MA07"), ("frage", "MA08"), ("frage", "MA12")],
    [("frage", "MA09"), ("frage", "MA10"), ("frage", "MA11"), ("frage", "MB01"), ("frage", "MB02")],
    # MB03 nur, wenn MB02_01 > 0 (darum eigene Seite nach MB02; Textfrage, die Variable heißt MB02_01, nicht MB02); Gesundheitsfragen nur mit Einwilligung EI02
    [("php", "if (value('MB02_01') > 0) { question('MB03'); }"),
     ("frage", "MB06"), ("frage", "MB09"),
     ("php", "if (value('EI02') == 1) { question('MB04'); question('MB07'); question('MB08'); }")],
    # Vorsorge nach BBK (neue Seite 6 seit 17.12.2026); VO04 = Gesundheitsdatum: nur mit EI02 und MB04 = ja
    [("frage", "VO01"), ("frage", "VO02"), ("frage", "VO03"),
     ("php", "if ((value('EI02') == 1) && (value('MB04') == 1)) { question('VO04'); }")],
    [("text", "pmt_intro"), ("frage", "SW01"), ("frage", "VU01"), ("frage", "BE01"), ("frage", "FU01"), ("frage", "AC01")],
    [("text", "pmt_intro"), ("frage", "RE01"), ("frage", "SE01"), ("frage", "RC01")],
    [("text", "padm_intro"), ("frage", "WK01"), ("frage", "BA01"), ("frage", "VS01")],
    [("frage", "AK01"), ("frage", "IS01"), ("frage", "IQ01")],
    [("frage", "VT01"), ("frage", "VT02"), ("text", "vignetten_intro")],
    [("php", _php_vignette(1))],
    [("php", _php_vignette(2))],
    [("php", _php_vignette(3))],
    [("frage", "AC02")],
    # Block A vor Block K (Review 3.8: am Ende sinkt die Antwortqualität)
    [("text", "annahmen_intro"), ("frage", "AV01"), ("frage", "AV08"), ("frage", "AV02"), ("frage", "AV03"),
     ("frage", "AV04"), ("frage", "AV05"),
     ("php", "if (value('MA04') == 1) { question('AV07'); }")],
    [("php", _php_compound(1))],
    [("php", _php_compound(2))],
    # Soziales Netz und Nachbarschaftshilfe (seit 19.12.2026): zwei Seiten NACH den Vignetten,
    # damit Fragen zu Nachbarn den Vignettenfaktor „Nachbarn unterwegs“ nicht beeinflussen
    [("text", "netz_intro"), ("frage", "SU01"), ("frage", "SU02"), ("frage", "SU03"), ("frage", "LN01"),
     ("frage", "NZ01"), ("frage", "NZ02"), ("frage", "NZ03")],
    # Blackout-Hilfe auf einer zweiten Seite (eine lange Seite wäre auf dem Smartphone zu viel)
    [("frage", "VT03"), ("php", PHP_HILFE), ("frage", "HB01"), ("frage", "HB02"), ("frage", "HB03")],
    # Akutfall und Kenntnis der Anlaufstelle (seit 17.12.2026) auf der Spielseite: keine neue Seite
    [("php", PHP_AKUTFALL), ("frage", "NF01"), ("frage", "AS01"), ("frage", "SG02"), ("php", PHP_TEILNAHMECODE)],
    [("frage", "ZE01"), ("frage", "ZE02")],
    [("php", PHP_CODE_ANZEIGEN), ("text", "ende")],
]


def rubriken_nach_kennung():
    """In SoSci gehört jede Frage zu der Rubrik, deren Kennung ihre ersten zwei
    Zeichen sind (KS01 -> Rubrik KS). Oben sind manche Rubriken zur besseren
    Lesbarkeit zusammengefasst (z. B. Compound: KH, KS, KI, KN, KA, KT); hier werden
    sie wieder nach Kennung aufgeteilt."""
    ergebnis = {}
    for titel, fragen in RUBRIKEN.values():
        for f in fragen:
            sid = f["kennung"][:2]
            ergebnis.setdefault(sid, (titel if sid in RUBRIKEN else f"{titel} ({sid})", []))[1].append(f)
    for sid, (_, fragen) in ergebnis.items():
        fragen.sort(key=lambda f: f["kennung"])
    return ergebnis
