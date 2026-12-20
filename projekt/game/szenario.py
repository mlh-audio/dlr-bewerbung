"""
Spiel-Logik für „72 Stunden ohne Strom“ – OHNE Grafik
=====================================================

Diese Datei enthält nur den Zustand der Spielwelt und die Regeln. Gezeichnet wird
in spiel.py. Die Trennung hat zwei Vorteile:
  1. Man kann die Logik ohne Fenster testen.
  2. Man sieht auf einen Blick, welche Reize (Stimuli) das Spiel zeigt und
     welche davon ins Log kommen. Das ist für die Auswertung entscheidend.

Experimentelles Design (wichtig für die Statistik)
--------------------------------------------------
Im simulierten Datensatz (01_survey_simulieren.py) kommt die Warnung immer ab
Stunde 12 und der Nachbar-Anteil steigt immer gleich (Stunde / 96). Dann sind
Warnung, Nachbarn und Dauer fast perfekt korreliert, und man könnte ihre Effekte
aus Spieldaten allein kaum trennen.

Deshalb wird hier jede Spielerin zufällig einer BEDINGUNG zugeteilt
(Between-Subjects-Faktoren, wie im faktoriellen Survey):
  - warnung_ab:     Stunde, ab der die amtliche Warnung kommt (6, 12, 24 oder nie)
  - nachbarn_tempo: wie schnell die Nachbarn losfahren (langsam, mittel, schnell)
Durch die Zufallszuteilung sind die Faktoren unabhängig von den Merkmalen der
Person, und die Effekte werden schätzbar.

Was ins Log kommt, ist der Reiz, den die Person TATSÄCHLICH gesehen hat:
  warnung  = 1, wenn die Warnung in dieser Stunde auf dem Bildschirm steht
  nachbarn = Anteil der 8 Nachbarhäuser, deren Auto weg ist (k / 8)
Die 8 Nachbarn entsprechen der Moore-Nachbarschaft in abm.py.

Gesundheitlicher Handlungsdruck (für „Apotheke / Arzt“)
-------------------------------------------------------
Ohne einen sichtbaren Grund gibt es im Spiel keinen Anlass, zur Apotheke oder zum
Arzt zu gehen. Deshalb zwei weitere Reize:
  - Medikamenten-Vorrat: Wer im Fragebogen angibt, dass im Haushalt regelmäßig
    Medikamente gebraucht werden, sieht einen Balken „Medikamente“, der abläuft.
    Der Startvorrat (1, 3 oder 7 Tage) wird ZUFÄLLIG zugeteilt (dritter Faktor),
    damit man seinen Effekt schätzen kann, unabhängig von den Merkmalen der Person.
  - Akuter Bedarf: In einer zufälligen Stunde (18, 36 oder nie; vierter Faktor) tritt
    ein Ereignis ein: mit Kindern „Dein Kind hat hohes Fieber“, sonst eine Verletzung.
    Der Bedarf bleibt sichtbar, bis man zur Apotheke / zum Arzt oder zum
    Notfall-Infopunkt (Notruf) geht.
Beide Reize stehen pro Stunde in verlauf.csv (Spalten medikamente_tage, akuter_bedarf).
game_long.csv bleibt exakt im Format der simulierten Daten.

Kältewelle (fünfter Faktor, 50 : 50 zufällig): Ab Stunde 36 meldet das Radio
„Strenger Frost bis −12 °C“, und die Wohnung kühlt doppelt so schnell aus.
Warum zufällig? Bekämen alle die Kältewelle in Stunde 36, wäre ihr Effekt nicht von
der Spieldauer zu trennen (perfekte Konfundierung). Mit Zufallszuteilung vergleicht
man in derselben Stunde Personen mit und ohne Kältewelle. Im Log: Spalte
„kaeltewelle“ in verlauf.csv (1 = in dieser Stunde aktiv) und die Bedingung in meta.json.
Die Kältewelle im ABM (abm.py) ist das Gegenstück dazu.

Heizung: Fast jede Heizung braucht Strom (Pumpe, Steuerung, Zündung). Wer im
Fragebogen eine Heizmöglichkeit ohne Strom angibt (z. B. Holzofen), dessen Wohnung
kühlt deutlich weniger aus.
"""
import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# ----------------------------------------------------------------------
# Gemeinsame Szenario-Werte (daten/szenario.json, seit 17.12.2026, Review 3 T6).
# Spiel, ABM, Survey-Texte, Karte und Web lesen dieselben Temperaturen. Alle Werte sind
# gesetzte ANNAHMEN. Fehlt die Datei, gelten dieselben Werte als Rückfall.
# ----------------------------------------------------------------------
_SZENARIO_DATEI = Path(__file__).resolve().parent.parent / "daten" / "szenario.json"
_RUECKFALL = {"temperatur": {"aussen_tag": 3.0, "aussen_nacht": 0.0, "tag_von_uhr": 8, "tag_bis_uhr": 17,
                             "innen_start": 20.0, "tau_stunden_min": 60.0, "tau_stunden_max": 150.0,
                             "innen_mit_ofen": 18.0, "warm_schwelle": 16.0, "kalt_schwelle": 12.0},
              "kaeltewelle": {"ab_stunde": 36, "aussen_tag": -8.0, "aussen_nacht": -12.0}}
try:
    SZENARIO = json.loads(_SZENARIO_DATEI.read_text(encoding="utf-8"))
except FileNotFoundError:
    SZENARIO = _RUECKFALL
TEMP = {**_RUECKFALL["temperatur"], **SZENARIO.get("temperatur", {})}
KAELTE = {**_RUECKFALL["kaeltewelle"], **SZENARIO.get("kaeltewelle", {})}

# Logik-Check (report/review_3_logik.md), von Marvin freigegeben am 17.12.2026.
# Diese Schlüssel legt Paket C in daten/szenario.json an. Solange sie dort fehlen,
# gelten die Rückfallwerte hier (gleiche Werte wie in der Abstimmung). ALLES ANNAHMEN.
def _aus_datei(schluessel, rueckfall):
    wert = SZENARIO.get(schluessel, rueckfall)
    return {**rueckfall, **wert} if isinstance(rueckfall, dict) and isinstance(wert, dict) else wert

# Öffnungszeiten [auf, zu) wie im ABM. Außerhalb: geschlossen_rest > 0 heißt Notdienst.
OEFFNUNG = _aus_datei("oeffnungszeiten", {"einkaufen": [7, 21], "tanken": [6, 22], "apotheke_arzt": [8, 20]})
GESCHLOSSEN_REST = _aus_datei("geschlossen_rest", {"einkaufen": 0.0, "tanken": 0.0, "apotheke_arzt": 0.2,
                                                   "anlaufstelle": 1.0})
# Mobilfunk: [ab Stunde nach Ausfallbeginn, Anteil funktionierender Standorte]
# (Review 3, Teil 2: viele Masten haben nur 30 min bis 2 h Batterie).
NETZ = _aus_datei("netz", {"verfuegbarkeit": [[0, 1.0], [1, 0.5], [2, 0.25], [8, 0.1]]})
# Notstrom: Anteil der Geschäfte mit Notstrom; nach diesel_stunden ist der Diesel leer
# (außer an der Anlaufstelle, die nachversorgt wird).
NOTSTROM = _aus_datei("notstrom", {"anteil": {"einkaufen": 0.15, "tanken": 0.08, "apotheke_arzt": 0.25,
                                              "anlaufstelle": 1.0}, "diesel_stunden": 48})
# Restbetrieb ohne Notstrom (Barverkauf an der Tür, Notdienst): Anteil der Kapazität
NOTSTROM["rest_ohne_strom"] = {**{"einkaufen": 0.15, "tanken": 0.0, "apotheke_arzt": 0.2, "anlaufstelle": 0.5},
                               **NOTSTROM.get("rest_ohne_strom", {})}
# Lautsprecherwagen und Aushänge (Berlin 2026: Hauptweg, erreichen aber nur einen Teil)
LAUTSPRECHER = _aus_datei("lautsprecher", {"empfang_pro_stunde": 0.05, "ab_stunden_nach_warnung": 2,
                                          "nur_tags": True})
# Einzelwerte aus dem Block abm_annahmen (je {"wert": …, "begruendung": …}); Rückfall wie in abm.py
_ABM = SZENARIO.get("abm_annahmen", {})


def _abm(schluessel, rueckfall):
    eintrag = _ABM.get(schluessel)
    return eintrag.get("wert", rueckfall) if isinstance(eintrag, dict) else rueckfall


AKUT_HAUSAPOTHEKE_LOEST = _abm("akut_hausapotheke_loest", 0.5)   # Hälfte der Fälle zu Hause lösbar
AKUT_SCHWER_ANTEIL = _abm("akut_schwer_anteil", 0.3)             # braucht Rettungsdienst/Klinik
AUTORADIO_RATE = _abm("autoradio_rate", 0.05)                    # bewusst ins Auto setzen, je Stunde
AUTO_LADEN = _abm("auto_laden_pro_fahrt", 0.3)                   # Handy lädt bei einer Fahrt
LEUCHTTURM_LADEN = _abm("leuchtturm_laden", 0.5)                 # Handy lädt am Infopunkt
RETTUNG_WARTEZEIT = [1, 4]       # Annahme Spiel: Stunden bis der Rettungsdienst kommt (gleichverteilt)
GESCHAEFTE_IN_REICHWEITE = 3     # Annahme: so viele Geschäfte einer Art erreicht man in einer Stunde
# Leitungswasser fällt gestuft aus: [ab Stunde, Anteil der Haushalte MIT Wasser] (zu prüfen)
WASSER = _aus_datei("wasser", {"verfuegbarkeit": [[0, 1.0], [24, 0.6], [36, 0.4]]})
# Bargeld: Kartenzahlung nur mit Netz; Geldautomaten gehen ab Stunde 0 nicht mehr.
# Ohne Bargeld und ohne Karte klappt ein Kauf nur mit ohne_bargeld_erfolg (anschreiben, leihen).
BARGELD = _aus_datei("bargeld", {"einkauf_euro": 40, "karte_braucht_netz": True, "ohne_bargeld_erfolg": 0.3})


def _stufe(kurve, h):
    """Wert einer Stufenkurve [[ab_stunde, wert], ...] in Stunde h."""
    wert = kurve[0][1]
    for ab, w in kurve:
        if h >= ab:
            wert = w
    return wert


# Erste Stunde, in der Haushalte das Leitungswasser verlieren (für die Radiomeldung)
WASSER_AB = next((ab for ab, w in WASSER["verfuegbarkeit"] if w < 1.0), None)


def _grad(wert):
    """-12.0 -> '-12 °C' (deutsches Komma, ohne unnötige Nachkommastelle)."""
    return (f"{wert:.0f}" if float(wert).is_integer() else f"{wert:.1f}".replace(".", ",")) + " °C"

# Reihenfolge = Tasten 1–6 im Spiel. "abwarten" bedeutet handeln = 0.
# Die Aktionsnamen sind dieselben wie in der Modellkette (parameter.json "aktionen")
# und im Survey (Paket D). Früher gab es nur "wohnung_verlassen"; das war unscharf und
# ist jetzt aufgeteilt in:
#   anlaufstelle      kurz zu einem Notfall-Infopunkt (Wärme, Informationen, Notruf);
#                     hat einen Ort und eine Kapazität, man kommt zurück
#   gebiet_verlassen  zu Verwandten außerhalb des Ausfallgebiets; beendet das Spiel
ENTSCHEIDUNGEN = ["abwarten", "einkaufen", "tanken", "apotheke_arzt", "anlaufstelle",
                  "gebiet_verlassen"]
BESCHRIFTUNG = {
    "abwarten": "Abwarten",
    "einkaufen": "Einkaufen",
    "tanken": "Tanken",
    "apotheke_arzt": "Apotheke / Arzt",
    "anlaufstelle": "Notfall-Infopunkt",
    "gebiet_verlassen": "Gebiet verlassen",
}

STUNDEN_GESAMT = 72
N_NACHBARN = 8                     # Moore-Nachbarschaft wie in abm.py
# 3 h = Standard im ABM seit Nachtrag 10 (Berlin 2026: erste MoWaS-Warnung nach 2 h 45 min)
WARNUNG_AB_OPTIONEN = [3, 6, 12, 24, None]       # None = es kommt keine Warnung
MEDIKAMENTE_START_OPTIONEN = [1.0, 3.0, 7.0]     # Tage Vorrat zu Beginn (nur wer Medikamente braucht)
AKUT_AB_OPTIONEN = [18, 36, None]                # Stunde des akuten Ereignisses, None = keins
KAELTEWELLE_AB = int(KAELTE["ab_stunde"])       # Stunde, ab der die Kältewelle (falls zugeteilt) gilt
KAELTE_RADIO = (f"Radio: Kältewelle! Strenger Frost bis {_grad(KAELTE['aussen_nacht'])}. "
                "Halten Sie mindestens einen Raum warm.")
NACHBARN_TEMPO_OPTIONEN = {"langsam": 0.5, "mittel": 1.0, "schnell": 1.5}

# Der Ausfall beginnt an einem Dienstag im Januar. Uhrzeit aus daten/szenario.json
# ("start_uhr" = Uhrzeit in Stunde 1, wie im ABM): Stunde h zeigt START_UHRZEIT + h.
# Bis 17.12.2026 begann das Spiel um 17 Uhr; angeglichen an Survey und ABM (Review 3, L15).
START_UHRZEIT = int(SZENARIO.get("start_uhr", 7)) - 1
WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
START_WOCHENTAG = 1  # Dienstag


def ziehe_bedingung(rng):
    """Teilt die Person zufällig einer Bedingung zu (siehe Kopf der Datei)."""
    warnung_ab = WARNUNG_AB_OPTIONEN[rng.integers(len(WARNUNG_AB_OPTIONEN))]
    tempo_name = list(NACHBARN_TEMPO_OPTIONEN)[rng.integers(len(NACHBARN_TEMPO_OPTIONEN))]
    # In welcher Reihenfolge fahren die 8 Nachbarn los? (nur fürs Bild, nicht fürs Log)
    reihenfolge = rng.permutation(N_NACHBARN).tolist()
    medikamente_start = MEDIKAMENTE_START_OPTIONEN[rng.integers(len(MEDIKAMENTE_START_OPTIONEN))]
    akut_ab = AKUT_AB_OPTIONEN[rng.integers(len(AKUT_AB_OPTIONEN))]
    kaeltewelle = bool(rng.random() < 0.5)
    # Zeitkonstante der Wohnung (wie schnell sie auskühlt), gleichverteilt wie im ABM:
    # kleiner Wert = Altbau, kühlt schnell aus; großer Wert = gedämmter Neubau.
    tau = round(float(rng.uniform(TEMP["tau_stunden_min"], TEMP["tau_stunden_max"])), 1)
    # Netz: Schwelle u ~ U(0, 1). Der eigene Mast fällt aus, sobald der Anteil
    # funktionierender Standorte unter u sinkt (gestufter Ausfall wie in Review 3).
    netz_schwelle = round(float(rng.random()), 3)
    # Wasser genauso: eigene Schwelle, Leitung trocken, sobald der Anteil darunter fällt
    wasser_schwelle = round(float(rng.random()), 3)
    # Nachtrag 10: Informationskette und Akutfall. Alle Zufallszüge passieren HIER, damit
    # der Verlauf allein aus der Bedingung folgt (und in meta.json nachvollziehbar ist).
    stunden = np.arange(1, STUNDEN_GESAMT + 1)
    autoradio_stunden = stunden[rng.random(STUNDEN_GESAMT) < AUTORADIO_RATE].tolist()
    lautsprecher_stunden = stunden[rng.random(STUNDEN_GESAMT) < LAUTSPRECHER["empfang_pro_stunde"]].tolist()
    extra = {
        "akku_start": round(float(rng.uniform(NETZ.get("akku_start_min", 0.3), NETZ.get("akku_start_max", 1.0))), 2),
        "autoradio_stunden": autoradio_stunden,          # Stunden, in denen man sich ins Auto setzt
        "lautsprecher_stunden": lautsprecher_stunden,    # Stunden, in denen der Wagen vorbeikommt
        "akut_schwer": bool(rng.random() < AKUT_SCHWER_ANTEIL),
        "akut_hausapotheke_u": round(float(rng.random()), 3),   # < 0,5: Hausapotheke reicht
        "rettung_wartezeit": int(rng.integers(RETTUNG_WARTEZEIT[0], RETTUNG_WARTEZEIT[1] + 1)),
    }
    return {**extra, "tau_stunden": tau, "netz_schwelle": netz_schwelle, "wasser_schwelle": wasser_schwelle,"warnung_ab": warnung_ab, "nachbarn_tempo": tempo_name,
            "medikamente_start": medikamente_start, "akut_ab": akut_ab,
            "kaeltewelle": kaeltewelle,
            "nachbarn_reihenfolge": reihenfolge}


@dataclass
class Spielstand:
    """Alles, was sich während eines Durchlaufs ändert."""
    bedingung: dict
    hat_auto: bool
    vorrat_tage: float               # Startwert aus dem Fragebogen
    braucht_medikamente: bool = False  # aus dem Fragebogen
    hat_kinder: bool = False           # aus dem Fragebogen (Text des akuten Ereignisses)
    heizung_ohne_strom: bool = False   # aus dem Fragebogen (z. B. Holzofen)
    hat_radio: bool = True             # Batterie-/Kurbel-/Autoradio (Spielangabe, BBK-Liste)
    bargeld_euro: float = 0.0          # Bargeld zu Hause (Spielangabe)
    wasser_tage: float = 0.0           # Trinkwasser in Flaschen/Kanistern (Spielangabe)
    gang_erfolg: object = ""           # 1/0: hat der letzte Gang geklappt? "" = kein Gang
    hat_hausapotheke: bool = False     # Spielangabe (BBK-Liste, wie vorsorge_hausapotheke)
    hat_powerbank: bool = False        # Spielangabe (wie vorsorge_powerbank): eine Ladung Reserve
    akku: float = 1.0                  # Handy-Akku 0..1 (Start aus der Bedingung)
    powerbank_genutzt: bool = False
    im_auto: bool = False              # war man in der letzten Stunde mit dem Auto unterwegs?
    kanaele: dict = field(default_factory=dict)   # Stunde -> Kanäle, die in dieser Stunde offen waren
    akut_zu_hause: bool = False        # akuter Fall mit der Hausapotheke gelöst
    notruf_stunde: object = None       # Stunde, in der der Notruf abgesetzt wurde
    medikamente_tage: float = 0.0    # wird in __post_init__ aus der Bedingung gesetzt
    akut_erledigt: bool = False      # war man nach dem Ereignis bei Apotheke / Arzt?
    stunde: int = 1                  # Stunden seit Beginn des Stromausfalls (1–72)
    tank_prozent: float = 40.0       # gesetzte Annahme: Tank zu 40 % voll
    zuhause: bool = True             # False, sobald man das Gebiet verlassen hat
    hat_gehandelt: bool = False      # schon einmal etwas anderes als "abwarten" gewählt?
    meldung: str = ""                # Rückmeldung zur letzten Entscheidung
    verlauf: list = field(default_factory=list)

    def __post_init__(self):
        if self.braucht_medikamente:
            self.medikamente_tage = float(self.bedingung["medikamente_start"])
        self.akku = float(self.bedingung.get("akku_start", 1.0))
        self.stunde_beginnen()

    # ------------------------------------------------------------------
    # Beginn jeder Stunde: Informationskanäle festhalten, Akutfall fortschreiben
    # ------------------------------------------------------------------
    def app_geht(self, stunde=None):
        """Handy empfängt nur mit Netz UND geladenem Akku."""
        return bool(self.netz(stunde) and self.akku > 0)

    def _melden(self, text_):
        """Hängt einen Hinweis an die Rückmeldung der Stunde an."""
        self.meldung = (self.meldung + " " + text_).strip()

    def stunde_beginnen(self):
        h = self.stunde
        if h > STUNDEN_GESAMT:
            return
        offen = set()
        if self.app_geht():
            offen.add("app")
        if self.hat_radio:
            offen.add("radio")
        # Autoradio: nur wer gerade gefahren ist oder sich bewusst ins Auto setzt
        if self.hat_auto and (self.im_auto or h in self.bedingung.get("autoradio_stunden", [])):
            offen.add("autoradio")
        # Lautsprecherwagen: frühestens 2 h nach der Warnung, nur tagsüber
        ab = self.bedingung["warnung_ab"]
        if (ab is not None and h >= ab + LAUTSPRECHER["ab_stunden_nach_warnung"]
                and h in self.bedingung.get("lautsprecher_stunden", [])
                and (self.ist_tag(h) or not LAUTSPRECHER.get("nur_tags", True))):
            offen.add("lautsprecher")
        self.kanaele[h] = offen
        # Akutfall: tritt er jetzt ein? Leichte Fälle löst die Hausapotheke zur Hälfte.
        if self.bedingung.get("akut_ab") == h:
            schwer = self.bedingung.get("akut_schwer", False)
            if (not schwer and self.hat_hausapotheke
                    and self.bedingung.get("akut_hausapotheke_u", 1.0) < AKUT_HAUSAPOTHEKE_LOEST):
                self.akut_zu_hause = True
                self.akut_erledigt = True
                self._melden("Notfall: " + self.akut_text() + " Mit deiner Hausapotheke kannst du "
                                "es selbst versorgen.")
            elif schwer and self.app_geht():
                # Mit Netz geht der Notruf von zu Hause
                self.notruf_stunde = h
                self._melden("Du rufst 112 an. Der Rettungsdienst ist unterwegs, aber es kann dauern.")
        # Rettungsdienst kommt nach der Wartezeit
        if (self.notruf_stunde is not None and not self.akut_erledigt
                and h >= self.notruf_stunde + self.bedingung.get("rettung_wartezeit", 2)):
            self.akut_erledigt = True
            self._melden("Der Rettungsdienst ist da und kümmert sich um den Notfall.")

    def radio_hoeren(self, stunde=None):
        """Hört man in dieser Stunde Radio (eigenes Gerät oder im Auto)?"""
        h = self.stunde if stunde is None else stunde
        return bool(self.kanaele.get(h, set()) & {"radio", "autoradio"})

    # ------------------------------------------------------------------
    # Reize, die das Spiel in der aktuellen Stunde zeigt
    # ------------------------------------------------------------------
    def netz(self, stunde=None):
        """1, wenn das eigene Handy in dieser Stunde Netz hat (gestufter Ausfall)."""
        h = self.stunde if stunde is None else stunde
        return int(self.bedingung.get("netz_schwelle", 0.0) < _stufe(NETZ["verfuegbarkeit"], h))

    def leitungswasser(self, stunde=None):
        """1, solange noch Wasser aus der Leitung kommt (Pumpen brauchen Strom)."""
        h = self.stunde if stunde is None else stunde
        return int(self.bedingung.get("wasser_schwelle", 0.0) < _stufe(WASSER["verfuegbarkeit"], h))

    def warnkanal(self, stunde=None):
        """Über welchen Weg die amtliche Warnung angekommen ist:
          'app'          Warn-App / Cell Broadcast (braucht Netz UND Akku)
          'radio'        Batterie- oder Kurbelradio
          'autoradio'    im Auto (nach einer Fahrt oder bewusst eingestiegen)
          'lautsprecher' Lautsprecherwagen / Aushang (tags, ab 2 h nach der Warnung)
          ''             noch nicht oder gar nicht
        Die Warnung gilt ab warnung_ab; sie kommt in der ersten Stunde an, in der ein
        Weg offen ist, und bleibt danach sichtbar (gespeichert bzw. gemerkt).
        Die Sirene fehlt absichtlich: Sie sagt nicht, was zu tun ist (Nachtrag 10, B12)."""
        h = self.stunde if stunde is None else stunde
        ab = self.bedingung["warnung_ab"]
        if ab is None or h < ab:
            return ""
        for t in range(ab, h + 1):
            offen = self.kanaele.get(t, set())
            for k in ("app", "radio", "autoradio", "lautsprecher"):
                if k in offen:
                    return k
        return ""

    def warnung(self, stunde=None):
        """1, wenn die amtliche Warnung in dieser Stunde auf dem Bildschirm steht.
        Seit dem Logik-Check hängt das vom Weg ab: ohne Netz und ohne Radio erreicht
        einen die Warnung nicht (game_long protokolliert den gesehenen Reiz)."""
        return int(self.warnkanal(stunde) != "")

    def oeffnung(self, aktion, stunde=None):
        """'offen', 'notdienst' oder 'zu' (Öffnungszeiten wie im ABM)."""
        h = self.stunde if stunde is None else stunde
        zeiten = OEFFNUNG.get(aktion)
        if zeiten is None:
            return "offen"
        u = (START_UHRZEIT + h) % 24
        auf, zu = zeiten
        offen = (auf <= u < zu) if auf < zu else (u >= auf or u < zu)
        if offen:
            return "offen"
        return "notdienst" if GESCHLOSSEN_REST.get(aktion, 0.0) > 0 else "zu"

    def gesperrt(self, stunde=None):
        """Aktionen, die in dieser Stunde nicht möglich sind, mit Grund (für die Knöpfe)."""
        h = self.stunde if stunde is None else stunde
        grund = {}
        if not self.hat_auto:
            grund["tanken"] = "kein Auto"
        for a in ("einkaufen", "tanken"):
            if a not in grund and self.oeffnung(a, h) == "zu":
                grund[a] = f"zu bis {OEFFNUNG[a][0]} Uhr"
        return grund

    def p_erfolg(self, aktion, stunde=None):
        """Wahrscheinlichkeit, in einer Stunde ein Geschäft mit Notstrom zu finden:
        1 − (1 − Anteil mit Notstrom)^Geschäfte in Reichweite. Nach diesel_stunden ist
        der Diesel leer (Anteil 0), außer an der Anlaufstelle. Notdienst: × geschlossen_rest
        wird NICHT gerechnet – nachts hat genau die Notdienst-Apotheke offen."""
        h = self.stunde if stunde is None else stunde
        anteil = NOTSTROM["anteil"].get(aktion, 1.0)
        diesel = NOTSTROM.get("diesel_stunden")
        if diesel is not None and h > diesel and aktion not in NOTSTROM.get("diesel_nachschub", ["anlaufstelle"]):
            anteil = 0.0
        # Seit Nachtrag 10 wie im ABM: Ohne Notstrom bleibt ein Restbetrieb (Barverkauf
        # an der Tür, Notdienst). Wirksamer Anteil = Notstrom + (1 − Notstrom) · Rest.
        rest = NOTSTROM["rest_ohne_strom"].get(aktion, 0.0)
        wirksam = anteil + (1 - anteil) * rest
        return 1 - (1 - wirksam) ** GESCHAEFTE_IN_REICHWEITE

    def bezahlen(self, rng):
        """Anteil eines Einkaufs, den man bezahlen kann (0..1), und zieht Bargeld ab.
        Mit Netz geht Kartenzahlung; ohne Netz nur bar. Fehlt Bargeld, klappt der
        Rest mit Wahrscheinlichkeit ohne_bargeld_erfolg (anschreiben, leihen)."""
        if self.netz() or not BARGELD.get("karte_braucht_netz", True):
            return 1.0
        preis = float(BARGELD["einkauf_euro"])
        anteil = min(1.0, self.bargeld_euro / preis) if preis > 0 else 1.0
        self.bargeld_euro = max(0.0, self.bargeld_euro - preis * anteil)
        if anteil < 1.0 and rng.random() < BARGELD.get("ohne_bargeld_erfolg", 0.0):
            anteil = 1.0
        return anteil

    def nachbarn_weg(self, stunde=None):
        """Wie viele der 8 Nachbarn sind schon losgefahren?

        Gleiche Grundform wie in der Simulation (Anteil = Stunde / 96, höchstens 75 %),
        aber mit Tempo-Faktor der Bedingung und auf ganze Häuser gerundet.
        """
        h = self.stunde if stunde is None else stunde
        tempo = NACHBARN_TEMPO_OPTIONEN[self.bedingung["nachbarn_tempo"]]
        anteil = min(0.75, tempo * h / 96)
        return int(round(anteil * N_NACHBARN))

    def nachbarn_anteil(self, stunde=None):
        return round(self.nachbarn_weg(stunde) / N_NACHBARN, 3)

    def akuter_bedarf(self, stunde=None):
        """1, wenn das akute Ereignis eingetreten und noch nicht versorgt ist."""
        h = self.stunde if stunde is None else stunde
        ab = self.bedingung["akut_ab"]
        return int(ab is not None and h >= ab and not self.akut_erledigt)

    def akut_text(self):
        if self.bedingung.get("akut_schwer"):
            if self.hat_kinder:
                return "Dein Kind hat hohes Fieber und bekommt kaum Luft."
            return "Du bist im Dunkeln auf der Treppe gestürzt. Das Handgelenk ist wohl gebrochen."
        if self.hat_kinder:
            return "Dein Kind hat hohes Fieber, und der Fiebersaft ist leer."
        return "Du hast dich an einer Scherbe tief geschnitten. Die Wunde blutet immer wieder."

    def kaeltewelle(self, stunde=None):
        """1, wenn die Kältewelle zugeteilt ist und in dieser Stunde schon gilt."""
        h = self.stunde if stunde is None else stunde
        return int(bool(self.bedingung.get("kaeltewelle")) and h >= KAELTEWELLE_AB)

    def ist_tag(self, stunde=None):
        """Hell (Tageswert der Außentemperatur) zwischen tag_von_uhr und tag_bis_uhr."""
        h = self.stunde if stunde is None else stunde
        u = (START_UHRZEIT + h) % 24
        return TEMP["tag_von_uhr"] <= u < TEMP["tag_bis_uhr"]

    def aussentemperatur(self, stunde=None):
        """Außentemperatur in °C wie im ABM (abm.aussentemperatur): Tag- oder Nachtwert,
        in der Kältewelle die kälteren Werte. Quelle: daten/szenario.json."""
        h = self.stunde if stunde is None else stunde
        werte = KAELTE if self.kaeltewelle(h) else TEMP
        return float(werte["aussen_tag"] if self.ist_tag(h) else werte["aussen_nacht"])

    def raumtemperatur(self, stunde=None):
        """Innentemperatur in °C, gleiche Regel wie im ABM (Newtonsche Abkühlung):
            T_innen(h) = T_außen(h) + (T_innen(h−1) − T_außen(h)) · exp(−1 / τ)
        Start 20 °C. τ (Stunden) ist je Person zufällig (Bedingung "tau_stunden").
        Fast jede Heizung braucht Strom (Pumpe, Steuerung, Zündung). Wer ohne Strom
        heizen kann (z. B. Holzofen), hält mindestens innen_mit_ofen (18 °C).
        Die Kurve wird Stunde für Stunde neu gerechnet (72 Schritte, kostet nichts)."""
        h_end = self.stunde if stunde is None else stunde
        tau = float(self.bedingung.get("tau_stunden", (TEMP["tau_stunden_min"] + TEMP["tau_stunden_max"]) / 2))
        halten = TEMP["innen_mit_ofen"] if self.heizung_ohne_strom else -math.inf
        t = float(TEMP["innen_start"])
        for h in range(1, h_end + 1):
            aussen = self.aussentemperatur(h)
            t = max(aussen + (t - aussen) * math.exp(-1.0 / tau), min(halten, t))
        return t

    def temperatur_stufe(self, t=None):
        """'warm' (≥ 16 °C), 'kuehl' (12–16 °C) oder 'kalt' (< 12 °C): Schwellen wie im ABM."""
        t = self.raumtemperatur() if t is None else t
        if t >= TEMP["warm_schwelle"]:
            return "warm"
        return "kuehl" if t >= TEMP["kalt_schwelle"] else "kalt"

    def uhrzeit(self, stunde=None):
        """Wochentag und Uhrzeit als Text, z. B. 'Dienstag, 18:00'."""
        h = self.stunde if stunde is None else stunde
        gesamt = START_UHRZEIT + h
        tag = WOCHENTAGE[(START_WOCHENTAG + gesamt // 24) % 7]
        return tag, f"{gesamt % 24:02d}:00"

    def tageszeit_stunde(self):
        return (START_UHRZEIT + self.stunde) % 24

    def vorbei(self):
        return self.stunde > STUNDEN_GESAMT or not self.zuhause

    # ------------------------------------------------------------------
    # Eine Entscheidung ausführen
    # ------------------------------------------------------------------
    def entscheiden(self, wahl, rng):
        """Führt die Entscheidung für die aktuelle Stunde aus und rückt die Uhr vor.

        Die Folgen (Rückmeldungstexte, Vorräte) sind gesetzte Annahmen und
        dienen nur dazu, dass sich das Spiel glaubwürdig anfühlt. Wichtig: Sie sind
        für alle Personen gleich und hängen nicht von der Bedingung ab.
        Ausnahme: Schlangen werden länger, je mehr Nachbarn unterwegs sind –
        das ist das soziale Signal, das auch das Modell enthält.
        """
        voll = self.nachbarn_anteil()          # grob: wie voll ist es draußen?
        self.gang_erfolg = ""
        # Sicherheitsnetz: gesperrte Aktionen (zu, kein Auto) zählen als abwarten.
        # Die Knöpfe sind dann ohnehin ausgegraut.
        if wahl in self.gesperrt():
            wahl = "abwarten"
        if wahl in ("einkaufen", "tanken", "apotheke_arzt"):
            # Hat überhaupt ein Geschäft in Reichweite Notstrom (und noch Diesel)?
            self.gang_erfolg = int(rng.random() < self.p_erfolg(wahl))
        if wahl == "abwarten":
            self.meldung = "Du bleibst zu Hause und wartest ab."
        elif wahl == "einkaufen" and not self.gang_erfolg:
            self.meldung = "Alle Supermärkte in der Nähe sind dunkel und geschlossen. Du kommst ohne Einkäufe zurück."
        elif wahl == "einkaufen":
            bezahlt = self.bezahlen(rng)
            plus = round(float(rng.uniform(1.0, 3.0) * (1 - 0.6 * voll)) * bezahlt, 1)
            self.vorrat_tage += plus
            schlange = "eine kurze" if voll < 0.3 else "eine lange"
            if bezahlt == 0:
                self.meldung = (f"Ein Markt mit Notstrom hat offen ({schlange} Schlange), aber ohne Netz "
                                "geht keine Kartenzahlung, und du hast kein Bargeld.")
            else:
                zahl = "mit Karte" if self.netz() else "bar"
                self.wasser_tage += round(bezahlt, 1)        # Wasser gibt es auch im Supermarkt
                self.meldung = (f"Supermarkt: {schlange} Schlange, du zahlst {zahl}. +{plus:.1f} Tage Essen, "
                                "dazu etwas Trinkwasser.")
        elif wahl == "tanken" and not self.gang_erfolg:
            self.meldung = "Ohne Strom laufen die Zapfsäulen nicht. Du findest keine Tankstelle mit Notstrom."
        elif wahl == "tanken":
            bezahlt = self.bezahlen(rng)
            plus = float(rng.uniform(15, 35) * (1 - 0.5 * voll)) * bezahlt
            self.tank_prozent = min(100.0, self.tank_prozent + plus)
            self.meldung = (f"An einer Notstrom-Tankstelle bekommst du +{plus:.0f} % Tank." if bezahlt > 0 else
                            "Die Notstrom-Tankstelle nimmt nur Bargeld, und du hast keins.")
        elif wahl == "apotheke_arzt" and not self.gang_erfolg:
            self.meldung = "Apotheke und Praxis in der Nähe sind ohne Strom geschlossen. Du kommst unversorgt zurück."
        elif wahl == "apotheke_arzt":
            art = "Die Notdienst-Apotheke" if self.oeffnung("apotheke_arzt") == "notdienst" else "Eine Apotheke mit Notstrom"
            teile = [f"{art} hat offen, die Wartezeit ist lang."]
            if self.braucht_medikamente:
                self.medikamente_tage += 7
                teile.append("+7 Tage Medikamente.")
            if self.akuter_bedarf() and self.bedingung.get("akut_schwer"):
                # Schwere Fälle brauchen den Rettungsdienst (Notruf), keine Apotheke
                teile.append("Für deinen Notfall braucht es den Rettungsdienst. Man schickt dich zum Notruf.")
            elif self.akuter_bedarf():
                self.akut_erledigt = True
                teile.append("Du bekommst, was du für den Notfall brauchst.")
            self.meldung = " ".join(teile)
        elif wahl == "anlaufstelle":
            teile = ["Am Notfall-Infopunkt ist es warm, es gibt Informationen und "
                     "man kann einen Notruf absetzen."]
            if not self.leitungswasser():
                self.wasser_tage += 1.0
                teile.append("Du bekommst Trinkwasser für einen Tag.")
            self.akku = min(1.0, self.akku + LEUCHTTURM_LADEN)
            teile.append("Dein Handy lädt etwas.")
            if self.akuter_bedarf() and self.bedingung.get("akut_schwer"):
                if self.notruf_stunde is None:
                    self.notruf_stunde = self.stunde
                    teile.append("Von hier wird der Rettungsdienst gerufen. Er kommt zu dir nach Hause.")
            elif self.akuter_bedarf():
                self.akut_erledigt = True
                teile.append("Sanitäter kümmern sich um deinen Notfall.")
            self.meldung = " ".join(teile)
        elif wahl == "gebiet_verlassen":
            self.meldung = "Du fährst zu Verwandten außerhalb des Ausfallgebiets."
            self.zuhause = False

        if wahl != "abwarten":
            self.hat_gehandelt = True
        # Eine Stunde vergeht: Vorräte und (wer fährt) Tank sinken
        self.vorrat_tage = max(0.0, self.vorrat_tage - 1 / 24)
        if not self.leitungswasser():           # ab dann zählt nur der Trinkwasservorrat
            self.wasser_tage = max(0.0, self.wasser_tage - 1 / 24)
        if self.braucht_medikamente:
            vorher = self.medikamente_tage
            self.medikamente_tage = max(0.0, self.medikamente_tage - 1 / 24)
            if vorher > 0 and self.medikamente_tage == 0:
                self.meldung += " Die Medikamente sind aufgebraucht."
        if wahl in ("einkaufen", "apotheke_arzt", "gebiet_verlassen") and self.hat_auto:
            self.tank_prozent = max(0.0, self.tank_prozent - 4)
        # Mit dem Auto unterwegs: Radio läuft, Handy lädt (wer ein Auto hat, fährt)
        self.im_auto = bool(self.hat_auto and wahl in ("einkaufen", "tanken", "apotheke_arzt", "anlaufstelle"))
        if self.im_auto:
            self.akku = min(1.0, self.akku + AUTO_LADEN)
        # Handy-Akku: ohne Netz sucht das Handy und verbraucht mehr
        verbrauch = NETZ.get("akku_verbrauch_pro_h", 0.02) if self.netz() else NETZ.get("akku_verbrauch_ohne_netz_pro_h", 0.03)
        self.akku = max(0.0, self.akku - verbrauch)
        if self.akku == 0 and self.hat_powerbank and not self.powerbank_genutzt:
            self.akku, self.powerbank_genutzt = 1.0, True
            self.meldung += " Dein Handy war leer, du lädst es mit der Powerbank."
        self.stunde += 1
        self.stunde_beginnen()


# ----------------------------------------------------------------------
# Neutrale Radiomeldungen: für alle Bedingungen gleich, damit sie die
# experimentellen Faktoren nicht überlagern. Sie enthalten bewusst KEINE
# Information über Warnung oder Verhalten anderer.
# ----------------------------------------------------------------------
RADIO = {
    1: "Radio (Batterie): Störung im Stromnetz, Ursache wird geprüft.",
    4: "Radio: Betroffen sind mehrere Stadtteile. Techniker sind unterwegs.",
    9: f"Radio: Tagsüber um {_grad(TEMP['aussen_tag'])}, nachts um {_grad(TEMP['aussen_nacht'])}, Glättegefahr.",
    16: "Radio: Ampeln sind ausgefallen, bitte vorsichtig fahren.",
    20: "Radio: Mobilfunk ist in weiten Teilen ausgefallen. Notruf über Infopunkte.",
    int(WASSER_AB or 999):
        "Radio: In vielen Haushalten kommt kein Leitungswasser mehr. Trinkwasser an den Infopunkten.",
    30: "Radio: Die Wiederherstellung dauert voraussichtlich länger.",
    40: "Radio: Bitte achten Sie auf ältere Nachbarinnen und Nachbarn.",
    # Bis 17.12.2026 kam hier ab Stunde 52 der Strom schrittweise zurück. Gestrichen
    # (Review 3, L4): ABM, Survey und Kipppunkte gehen von vollen 72 Stunden aus.
    52: "Radio: Ein Ende des Ausfalls ist noch nicht absehbar.",
    64: "Radio: Die Reparaturen dauern an. Bitte halten Sie durch und helfen Sie einander.",
}


def radiomeldung(stunde, kaeltewelle=False):
    """Letzte Radiomeldung bis zu dieser Stunde. Mit Kältewelle läuft ab Stunde 36
    16 Stunden lang die Frostmeldung (danach wieder die normalen Meldungen)."""
    if kaeltewelle and KAELTEWELLE_AB <= stunde < KAELTEWELLE_AB + 16:
        return KAELTE_RADIO
    schluessel = [h for h in RADIO if h <= stunde]
    return RADIO[max(schluessel)] if schluessel else ""


WARNTEXT = ("AMTLICHE WARNUNG: Großflächiger Stromausfall, Dauer unbestimmt. "
            "Bleiben Sie möglichst zu Hause, legen Sie Wasser und Lebensmittel bereit, "
            "Notruf nur in echten Notfällen.")
