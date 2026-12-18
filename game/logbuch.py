"""
Logging für das Serious Game
============================

Pro Durchlauf (eine „Sitzung“) entstehen diese Dateien:
  game/logs/       echte Sitzungen MIT Teilnahmecode (nur diese wertet 02_auswertung.py aus)
  game/logs_demo/  Sitzungen ohne Code (Demo, wird nie ausgewertet)
  game/logs_test/  Bot- und Testläufe

  sitzung_<id>_code.csv       person, teilnahmecode  (nur mit Code)
                              Verknüpfung zum Online-Survey: Über den Code findet die
                              Auswertung die Survey-Antworten dieser Person.
  sitzung_<id>_setup.csv      person + die fünf Spielangaben (kinder, auto, vorrat_tage,
                              medikamente, heizung_ohne_strom). Nur für den Spielablauf
                              und als Abgleich mit dem Survey, NICHT als Personendaten.
  sitzung_<id>_game_long.csv  EXAKT wie daten/game_long.csv
                              (person, stunde, warnung, nachbarn, handeln, aktion, reaktionszeit_s,
                               reaktion, reaktion_detail)
                              eine Zeile pro Stunde BIS EINSCHLIESSLICH zur ersten Handlung
  sitzung_<id>_verlauf.csv    ALLE Entscheidungen bis Spielende, mit Zusatzspalten
                              (Uhrzeit, Vorräte, Tank, Bedingung …) – für spätere Analysen
  sitzung_<id>_meta.json      Bedingung, Teilnahmecode, Zeitpunkte, abgebrochen ja/nein, Version

Früher schrieb das Spiel eine eigene Zeile im Format von personen.csv. Seit dem
PMT/PADM-Umbau hat personen.csv 59 Spalten; die kommen jetzt aus dem Survey.

Warum endet game_long bei der ersten Handlung?
  So ist auch der simulierte Datensatz aufgebaut, und so wertet 02_auswertung.py
  ihn aus: als „diskrete Ereigniszeit“ (discrete-time hazard). Jede Zeile fragt:
  „Handelt die Person in DIESER Stunde, gegeben, dass sie bisher nicht gehandelt
  hat?“ Nach dem ersten Handeln ist die Person nicht mehr „unter Risiko“.
  Wer das Spiel abbricht, hat nur Zeilen mit handeln = 0: Das ist eine
  rechtszensierte Beobachtung und trotzdem gültig.

Jede Zeile wird SOFORT geschrieben (flush), damit bei einem Absturz nichts verloren geht.

Die Spiel-ID ist eine Zahl aus Datum und Uhrzeit (JJMMTTHHMMSS), z. B. 261217143005.
Bei der Verknüpfung ersetzt die Auswertung sie durch die person-ID aus dem Survey.
"""
import csv
import json
import time
from pathlib import Path

ORDNER_SPIEL = Path(__file__).parent
# Reihenfolge wie im neuen daten/personen.csv (festgelegt mit der Modellkette, Paket C):
# medikamente und heizung_ohne_strom stehen direkt nach vorrat_tage.
# (alte Liste, bis Version 0.2 für sitzung_<id>_personen.csv genutzt; bleibt zur Doku)
SPALTEN_PERSONEN = ["person", "alter", "kinder", "auto", "erfahrung", "vorrat_tage",
                    "medikamente", "heizung_ohne_strom",
                    "schwere_1", "selbstw_1", "schwere_2", "selbstw_2", "schwere_3", "selbstw_3"]
SPALTEN_CODE = ["person", "teilnahmecode"]
SPALTEN_SETUP = ["person", "kinder", "auto", "vorrat_tage", "medikamente", "heizung_ohne_strom",
                 "kanal_batterieradio", "bargeld", "wasser_tage",
                 "vorsorge_hausapotheke", "vorsorge_powerbank"]
# reaktion, reaktion_detail: Gesamtreaktion nach der ersten Warnung (adaptiv, informieren,
# abwarten, maladaptiv + horten/verdraengen). Leer, solange noch nicht gefragt (vor der
# Warnung oder in der Bedingung ohne Warnung); dann nimmt 02 den Erwartungswert.
SPALTEN_GAME = ["person", "stunde", "warnung", "nachbarn", "handeln", "aktion", "reaktionszeit_s",
                "reaktion", "reaktion_detail"]
SPALTEN_VERLAUF = SPALTEN_GAME + ["wahl", "wochentag", "uhrzeit", "vorrat_tage", "tank_prozent",
                                  "raumtemperatur", "medikamente_tage", "akuter_bedarf",
                                  "kaeltewelle", "warnung_ab", "nachbarn_tempo", "medikamente_start",
                                  "akut_ab", "kaeltewelle_zugeteilt", "aussentemperatur", "tau_stunden",
                                  "netz", "warnkanal", "leitungswasser", "wasser_tage", "bargeld_euro",
                                  "gesperrt", "gang_erfolg", "netz_schwelle", "wasser_schwelle",
                                  "akku", "radio_hoeren", "kanaele", "akut_schwer", "akut_zu_hause",
                                  "notruf_stunde"]
VERSION = "0.7"  # 0.2: Kältewelle; 0.3: Teilnahmecode; 0.4: Reaktionsfrage, tanken nur mit Auto;
                 # 0.5: Temperaturen aus daten/szenario.json, Außentemperatur + tau im Verlauf;
                 # 0.6: Logik-Check (Öffnungszeiten, Netz, Notstrom, Wasser, Bargeld, Start 7 Uhr);
                 # 0.7: Nachtrag 10 (Akku, Autoradio, Lautsprecherwagen, Akutfall leicht/schwer)


class Logbuch:
    def __init__(self, test=False):
        self.test = test
        self._ordner_setzen("logs_test" if test else "logs")
        self.meta = {"person": self.person, "version": VERSION, "test": test,
                     "start": time.strftime("%Y-%m-%d %H:%M:%S"), "abgebrochen": True,
                     "hinweis": "Prototyp; Personendaten kommen über den Teilnahmecode aus dem Online-Survey."}
        self._game_offen = True        # wird False nach der ersten Handlung
        self._game_datei = None
        self._verlauf_datei = None

    def _ordner_setzen(self, name):
        """Ordner und Spiel-ID festlegen (ID = Datum/Uhrzeit, eindeutig im Ordner)."""
        self.ordner = ORDNER_SPIEL / name
        self.ordner.mkdir(exist_ok=True)
        self.person = int(time.strftime("%y%m%d%H%M%S"))
        # Falls zwei Sitzungen in derselben Sekunde starten (nur bei Tests denkbar)
        while (self.ordner / f"sitzung_{self.person}_meta.json").exists():
            self.person += 1
        self.prefix = self.ordner / f"sitzung_{self.person}"
        if hasattr(self, "meta"):
            self.meta["person"] = self.person

    def _meta_schreiben(self):
        Path(f"{self.prefix}_meta.json").write_text(
            json.dumps(self.meta, indent=2, ensure_ascii=False))

    def _csv_zeile(self, endung, spalten, zeile):
        with open(f"{self.prefix}_{endung}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=spalten)
            w.writeheader()
            w.writerow({k: zeile[k] for k in spalten})

    def sitzung_beginnen(self, teilnahmecode, antworten, bedingung):
        """Schreibt Code- und Setup-Datei und öffnet die Entscheidungs-Logs.
        Ohne Code (Demo) wandert die Sitzung nach game/logs_demo/."""
        if teilnahmecode is None and not self.test:
            self._ordner_setzen("logs_demo")
        self.meta["teilnahmecode"] = teilnahmecode
        self.meta["modus"] = "test" if self.test else ("demo" if teilnahmecode is None else "echt")
        if teilnahmecode is not None:
            self._csv_zeile("code", SPALTEN_CODE, {"person": self.person, "teilnahmecode": teilnahmecode})
        self._csv_zeile("setup", SPALTEN_SETUP, {"person": self.person, **antworten})
        self.meta["bedingung"] = {k: v for k, v in bedingung.items()}
        self._meta_schreiben()
        # Die beiden Entscheidungs-Logs öffnen und Kopfzeilen schreiben
        self._game_datei = open(f"{self.prefix}_game_long.csv", "w", newline="")
        self._game = csv.DictWriter(self._game_datei, fieldnames=SPALTEN_GAME)
        self._game.writeheader()
        self._verlauf_datei = open(f"{self.prefix}_verlauf.csv", "w", newline="")
        self._verlauf = csv.DictWriter(self._verlauf_datei, fieldnames=SPALTEN_VERLAUF)
        self._verlauf.writeheader()

    def reaktion_merken(self, stunde, wert, reaktionszeit_s):
        """Gesamtreaktion (einmal nach der ersten Warnung) in meta.json festhalten."""
        self.meta["reaktion"] = {"stunde": stunde, "reaktion": wert[0], "reaktion_detail": wert[1],
                                 "reaktionszeit_s": round(reaktionszeit_s, 2)}
        self._meta_schreiben()

    def entscheidung(self, stand, wahl, reaktionszeit_s, reaktion="", reaktion_detail=""):
        """Protokolliert eine Entscheidung. Muss VOR stand.entscheiden() aufgerufen
        werden, damit Stunde, Warnung und Nachbarn den gezeigten Reiz beschreiben."""
        handeln = int(wahl != "abwarten")
        zeile = {
            "person": self.person,
            "stunde": stand.stunde,
            "warnung": stand.warnung(),
            "nachbarn": stand.nachbarn_anteil(),
            "handeln": handeln,
            "aktion": wahl if handeln else "",          # leer wie im simulierten Log
            "reaktionszeit_s": round(reaktionszeit_s, 2),
            "reaktion": reaktion,
            "reaktion_detail": reaktion_detail,
        }
        if self._game_offen:
            self._game.writerow(zeile)
            self._game_datei.flush()
            if handeln:
                self._game_offen = False
                self.meta["erste_handlung_stunde"] = stand.stunde
                self.meta["erste_handlung"] = wahl
        tag, uhr = stand.uhrzeit()
        # verlauf-Zeile erst nach der Entscheidung schreiben (gang_erfolg steht dann fest)
        self._verlauf_offen = {
            **zeile, "wahl": wahl, "wochentag": tag, "uhrzeit": uhr,
            "vorrat_tage": round(stand.vorrat_tage, 2),
            "tank_prozent": round(stand.tank_prozent, 1),
            "raumtemperatur": round(stand.raumtemperatur(), 1),
            "medikamente_tage": round(stand.medikamente_tage, 2) if stand.braucht_medikamente else "",
            "akuter_bedarf": stand.akuter_bedarf(),
            "kaeltewelle": stand.kaeltewelle(),
            "kaeltewelle_zugeteilt": int(bool(stand.bedingung.get("kaeltewelle"))),
            "warnung_ab": stand.bedingung["warnung_ab"],
            "nachbarn_tempo": stand.bedingung["nachbarn_tempo"],
            "medikamente_start": stand.bedingung["medikamente_start"],
            "akut_ab": stand.bedingung["akut_ab"],
            "aussentemperatur": stand.aussentemperatur(),
            "tau_stunden": stand.bedingung.get("tau_stunden", ""),
            # Logik-Check: Netz, Warnweg, Wasser, Geld, gesperrte Aktionen (Stand VOR der Wahl)
            "netz": stand.netz(), "warnkanal": stand.warnkanal(),
            "leitungswasser": stand.leitungswasser(),
            "wasser_tage": round(stand.wasser_tage, 2), "bargeld_euro": round(stand.bargeld_euro),
            "gesperrt": "|".join(sorted(stand.gesperrt())),
            "gang_erfolg": "",             # wird nach der Entscheidung nachgetragen, siehe unten
            "netz_schwelle": stand.bedingung.get("netz_schwelle", ""),
            "wasser_schwelle": stand.bedingung.get("wasser_schwelle", ""),
            # Nachtrag 10: Akku, Radio, offene Kanäle dieser Stunde, Akutfall
            "akku": round(stand.akku, 2), "radio_hoeren": int(stand.radio_hoeren()),
            "kanaele": "|".join(sorted(stand.kanaele.get(stand.stunde, set()))),
            "akut_schwer": int(bool(stand.bedingung.get("akut_schwer"))),
            "akut_zu_hause": int(stand.akut_zu_hause),
            "notruf_stunde": "" if stand.notruf_stunde is None else stand.notruf_stunde,
        }

    def ergebnis(self, stand):
        """Nach stand.entscheiden(): trägt ein, ob der Gang geklappt hat, und schreibt
        die verlauf-Zeile dieser Stunde."""
        if getattr(self, "_verlauf_offen", None) is None:
            return
        self._verlauf_offen["gang_erfolg"] = stand.gang_erfolg
        self._verlauf.writerow(self._verlauf_offen)
        self._verlauf_datei.flush()
        self._verlauf_offen = None

    def abschliessen(self, regulaer=True):
        """Am Spielende (oder beim Schließen des Fensters) aufrufen."""
        self.meta["abgebrochen"] = not regulaer
        self.meta["ende"] = time.strftime("%Y-%m-%d %H:%M:%S")
        if self._game_datei is not None:
            self._game_datei.close()
            self._verlauf_datei.close()
            self._meta_schreiben()
        else:
            # Abbruch schon im Fragebogen: keine Spieldaten, nur Meta-Datei als Spur
            self.meta["abbruch_im_fragebogen"] = True
            self._meta_schreiben()
