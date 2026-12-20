"""
„72 Stunden ohne Strom“ – ein Serious-Game-Prototyp mit PyGame
==============================================================

Start (aus dem Projektordner):
    .venv/bin/python game/spiel.py

Optionen (vor allem zum Testen):
    --bot               Ein „Bot“ füllt den Fragebogen aus und spielt nach dem wahren
                        Entscheidungsmodell aus daten/wahre_parameter.json.
                        Logs landen in game/logs_test/ (nie in der Auswertung).
    --schnell           Keine Animationen (für schnelle Tests)
    --screenshot DATEI  Speichert ein Bild des Spielfelds ...
    --bei-stunde N      ... in Stunde N (Standard 20)
    --seed N            Zufallsstartwert (Bedingung, Bot-Antworten)

Ablauf:
    1. Einwilligung      Was passiert mit den Daten? (Alles bleibt lokal.)
    2. Fragebogen        Merkmale + PMT-Items, gleiche Variablen wie daten/personen.csv
    3. Einführung        Szenario: Stromausfall an einem Dienstag im Januar, 17 Uhr
    4. Spiel             72 Runden à 1 Spielstunde. Jede Runde: Entscheidung (Tasten 1–6)
    5. Ende              Rückmeldung + Vergleich mit den simulierten Spielern

Aufbau des Codes:
    szenario.py   Spielwelt und Regeln (ohne Grafik)
    fragebogen.py Fragen und Eingabeprüfung
    logbuch.py    Schreibt die Logs (Format wie daten/game_long.csv)
    spiel.py      Diese Datei: Fenster, Zeichnen, Eingabe, Szenen

Szenen-Prinzip: Jede Szene (Einwilligung, Fragebogen, ...) ist eine Klasse mit
    ereignis(e)   reagiert auf Tastatur/Maus
    update(dt)    rechnet Animationen weiter (dt = Sekunden seit letztem Bild)
    zeichnen(f)   malt sich auf die Fläche f
    bot(rng)      was der Bot in dieser Szene tun würde
Die App wechselt zwischen den Szenen. Das ist ein übliches Muster in PyGame-Spielen.
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pygame

import fragebogen as fb
import teilnahmecode as tc
import szenario as sz
from logbuch import Logbuch

ORDNER = Path(__file__).parent
PROJEKT = ORDNER.parent
BREITE, HOEHE = 1200, 780
FPS = 60

# Farben (R, G, B)
WEISS = (245, 245, 240)
SCHWARZ = (20, 20, 25)
GRAU = (120, 125, 135)
HELLGRAU = (200, 203, 210)
DUNKEL = (35, 38, 48)
PANEL = (48, 52, 64)
ROT = (200, 45, 45)
GELB = (250, 200, 80)
GRUEN = (80, 170, 110)
BLAU = (70, 130, 200)
ORANGE = (230, 140, 50)


# ===========================================================================
# Kleine Hilfen: Schrift, Textumbruch, Knöpfe
# ===========================================================================
_schrift_cache = {}


def schrift(groesse, fett=False):
    """Systemschrift mit Umlauten. Wird zwischengespeichert, weil das Laden dauert."""
    key = (groesse, fett)
    if key not in _schrift_cache:
        _schrift_cache[key] = pygame.font.SysFont(
            "helveticaneue,helvetica,arial,dejavusans", groesse, bold=fett)
    return _schrift_cache[key]


def text(flaeche, inhalt, pos, groesse=20, farbe=WEISS, fett=False, zentriert=False):
    bild = schrift(groesse, fett).render(inhalt, True, farbe)
    rect = bild.get_rect(center=pos) if zentriert else bild.get_rect(topleft=pos)
    flaeche.blit(bild, rect)
    return rect


def umbrechen(inhalt, groesse, max_breite, fett=False):
    """Teilt einen Text in Zeilen, die höchstens max_breite Pixel breit sind."""
    f = schrift(groesse, fett)
    zeilen, aktuell = [], ""
    for wort in inhalt.split():
        probe = (aktuell + " " + wort).strip()
        if f.size(probe)[0] <= max_breite:
            aktuell = probe
        else:
            zeilen.append(aktuell)
            aktuell = wort
    if aktuell:
        zeilen.append(aktuell)
    return zeilen


def textblock(flaeche, inhalt, pos, max_breite, groesse=20, farbe=WEISS, fett=False, abstand=1.3):
    """Mehrzeiliger Text. Gibt die y-Position unter dem Block zurück."""
    x, y = pos
    for zeile in umbrechen(inhalt, groesse, max_breite, fett):
        text(flaeche, zeile, (x, y), groesse, farbe, fett)
        y += int(groesse * abstand)
    return y


class Knopf:
    """Ein anklickbarer Knopf mit optionaler Taste (z. B. '1')."""

    def __init__(self, rect, beschriftung, wert, taste=None, farbe=BLAU):
        self.rect = pygame.Rect(rect)
        self.beschriftung, self.wert, self.taste, self.farbe = beschriftung, wert, taste, farbe

    def zeichnen(self, f, aktiv=True, gewaehlt=False):
        maus = self.rect.collidepoint(pygame.mouse.get_pos())
        farbe = self.farbe if aktiv else GRAU
        if aktiv and maus:
            farbe = tuple(min(255, c + 30) for c in farbe)
        pygame.draw.rect(f, farbe, self.rect, border_radius=10)
        if gewaehlt:
            pygame.draw.rect(f, GELB, self.rect, width=3, border_radius=10)
        zeilen = umbrechen(self.beschriftung, 20, self.rect.w - 16, fett=True)
        y0 = self.rect.centery - (len(zeilen) - 1) * 12
        if self.taste and self.taste != self.beschriftung:   # Tastenhinweis oben links
            text(f, self.taste, (self.rect.x + 10, self.rect.y + 6), 15, HELLGRAU)
        for i, z in enumerate(zeilen):
            text(f, z, (self.rect.centerx, y0 + i * 24), 20, WEISS, fett=True, zentriert=True)

    def getroffen(self, e):
        """True, wenn das Ereignis diesen Knopf auslöst (Klick oder Taste)."""
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            return self.rect.collidepoint(e.pos)
        if e.type == pygame.KEYDOWN and self.taste:
            return e.unicode.lower() == self.taste.lower()
        return False


# ===========================================================================
# Szene 1: Einwilligung
# ===========================================================================
class Einwilligung:
    def __init__(self, app):
        self.app = app
        self.weiter = Knopf((BREITE // 2 - 170, 620, 340, 60), "Einverstanden, weiter", True, "Enter", GRUEN)

    def ereignis(self, e):
        if self.weiter.getroffen(e) or (e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN):
            self.app.wechsel(Codeeingabe(self.app))

    def update(self, dt):
        pass

    def zeichnen(self, f):
        f.fill(DUNKEL)
        text(f, "72 Stunden ohne Strom", (BREITE // 2, 110), 52, WEISS, True, zentriert=True)
        text(f, "Ein Serious-Game-Prototyp zur Erhebung von Verhalten in einer Krise",
             (BREITE // 2, 170), 22, HELLGRAU, zentriert=True)
        absaetze = [
            "Du erlebst einen großflächigen Stromausfall Stunde für Stunde. In jeder Spielstunde "
            "entscheidest du, was du tust: abwarten, einkaufen, tanken, zur Apotheke oder zum Arzt "
            "gehen, einen Notfall-Infopunkt aufsuchen oder das Gebiet verlassen.",
            "Vorher gibst du den Teilnahmecode ein, den du am Ende des Online-Fragebogens bekommen "
            "hast, und beantwortest fünf kurze Fragen zu deinem Haushalt. Über den Code werden deine "
            "Fragebogen-Antworten und deine Spielentscheidungen zusammengeführt. Gespeichert werden "
            "deine Entscheidungen und wie lange du für jede brauchst (Reaktionszeit). Kein Name, "
            "keine E-Mail.",
            "Alle Daten bleiben lokal auf diesem Rechner im Ordner game/logs/. Du kannst jederzeit mit "
            "Esc oder durch Schließen des Fensters aufhören.",
        ]
        y = 240
        for a in absaetze:
            y = textblock(f, a, (200, y), BREITE - 400, 21, WEISS) + 16
        self.weiter.zeichnen(f)

    def bot(self, rng):
        self.app.wechsel(Codeeingabe(self.app))


# ===========================================================================
# Szene 2a: Teilnahmecode (Verknüpfung mit dem Online-Survey)
# ===========================================================================
class Codeeingabe:
    """Eingabe des Codes aus dem Online-Fragebogen. Ohne Code: Demo-Modus, dessen
    Logs nach game/logs_demo/ gehen und nie ausgewertet werden."""

    def __init__(self, app):
        self.app = app
        self.eingabe = ""
        self.fehler = ""
        self.weiter = Knopf((BREITE // 2 - 110, 470, 220, 60), "Weiter", "weiter", "Enter", GRUEN)
        self.demo = Knopf((BREITE // 2 - 280, 640, 560, 50), "Ohne Code spielen (Demo, wird nicht ausgewertet)",
                          "demo", None, GRAU)

    def bestaetigen(self):
        self.fehler = tc.fehlertext(self.eingabe)
        if not self.fehler:
            self.app.code_fertig(tc.normalisieren(self.eingabe))

    def ereignis(self, e):
        if self.demo.getroffen(e):
            self.app.code_fertig(None)
        elif self.weiter.getroffen(e):
            self.bestaetigen()
        elif e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.bestaetigen()
            elif e.key == pygame.K_BACKSPACE:
                self.eingabe = self.eingabe[:-1]
            elif e.unicode and e.unicode.strip() and len(self.eingabe) < tc.LAENGE:
                self.eingabe += e.unicode.upper()

    def update(self, dt):
        pass

    def zeichnen(self, f):
        f.fill(DUNKEL)
        text(f, "Dein Teilnahmecode", (BREITE // 2, 150), 40, WEISS, True, zentriert=True)
        textblock(f, "Am Ende des Online-Fragebogens hast du einen Code aus sechs Zeichen bekommen "
                  "(z. B. K7M2Q7). Gib ihn hier ein. Groß- und Kleinschreibung ist egal.",
                  (260, 210), BREITE - 520, 21, HELLGRAU)
        feld = pygame.Rect(BREITE // 2 - 170, 340, 340, 80)
        pygame.draw.rect(f, WEISS, feld, border_radius=10)
        cursor = "|" if int(time.time() * 2) % 2 == 0 and len(self.eingabe) < tc.LAENGE else ""
        text(f, " ".join(self.eingabe) + cursor, feld.center, 44, SCHWARZ, True, zentriert=True)
        if self.fehler:
            text(f, self.fehler, (BREITE // 2, 440), 20, (255, 120, 120), zentriert=True)
        self.weiter.zeichnen(f)
        self.demo.zeichnen(f)

    def bot(self, rng):
        # Der Bot "hat" einen gültigen Code (Testläufe landen ohnehin in game/logs_test/)
        self.eingabe = tc.neuer_code(rng)
        self.bestaetigen()


# ===========================================================================
# Szene 2b: Kurze Angaben für den Spielablauf
# ===========================================================================
class Fragebogen:
    def __init__(self, app):
        self.app = app
        self.nr = 0
        self.antworten = {}
        self.eingabe = ""
        self.fehler = ""
        self.zurueck = Knopf((60, HOEHE - 90, 150, 50), "Zurück", "zurück", None, GRAU)

    @property
    def frage(self):
        return fb.FRAGEN_SPIEL[self.nr]

    def knoepfe(self):
        typ = self.frage["typ"]
        if typ == "janein":
            return [Knopf((BREITE // 2 - 230, 420, 200, 70), "Ja", 1, "J"),
                    Knopf((BREITE // 2 + 30, 420, 200, 70), "Nein", 0, "N")]
        if typ == "likert":
            b, l = 150, 20
            x0 = BREITE // 2 - (5 * b + 4 * l) // 2
            return [Knopf((x0 + i * (b + l), 420, b, 80), str(i + 1), i + 1, str(i + 1))
                    for i in range(5)]
        if typ == "auswahl":                     # feste Antwortklassen, Tasten 1, 2, …
            opt = self.frage["optionen"]
            b, l = 200, 20
            x0 = BREITE // 2 - (len(opt) * b + (len(opt) - 1) * l) // 2
            return [Knopf((x0 + i * (b + l), 420, b, 80), lab, wert, str(i + 1))
                    for i, (lab, wert) in enumerate(opt)]
        return [Knopf((BREITE // 2 - 100, 480, 200, 60), "Weiter", "weiter", "Enter", GRUEN)]

    def beantworten(self, wert):
        self.antworten[self.frage["spalte"]] = wert
        self.eingabe, self.fehler = "", ""
        if self.nr + 1 < len(fb.FRAGEN_SPIEL):
            self.nr += 1
            # Beim Zurückgehen steht die alte Antwort wieder im Feld
            alt = self.antworten.get(self.frage["spalte"])
            if self.frage["typ"] == "zahl" and alt is not None:
                self.eingabe = str(alt).replace(".", ",")
        else:
            self.app.fragebogen_fertig(self.antworten)

    def zahl_bestaetigen(self):
        wert, self.fehler = fb.pruefe_zahl(self.frage, self.eingabe)
        if wert is not None:
            self.beantworten(wert)

    def ereignis(self, e):
        if self.zurueck.getroffen(e) and self.nr > 0:
            self.nr -= 1
            alt = self.antworten.get(self.frage["spalte"])
            self.eingabe = str(alt).replace(".", ",") if (alt is not None and self.frage["typ"] == "zahl") else ""
            self.fehler = ""
            return
        if self.frage["typ"] == "zahl":
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.zahl_bestaetigen()
                elif e.key == pygame.K_BACKSPACE:
                    self.eingabe = self.eingabe[:-1]
                elif e.unicode and e.unicode in "0123456789,." and len(self.eingabe) < 5:
                    self.eingabe += e.unicode
            elif self.knoepfe()[0].getroffen(e):
                self.zahl_bestaetigen()
            return
        for k in self.knoepfe():
            if k.getroffen(e):
                self.beantworten(k.wert)
                return

    def update(self, dt):
        pass

    def zeichnen(self, f):
        f.fill(DUNKEL)
        n = len(fb.FRAGEN_SPIEL)
        # Fortschrittsbalken
        pygame.draw.rect(f, PANEL, (60, 40, BREITE - 120, 12), border_radius=6)
        pygame.draw.rect(f, GRUEN, (60, 40, int((BREITE - 120) * self.nr / n), 12), border_radius=6)
        text(f, f"Frage {self.nr + 1} von {n}  –  kurze Angaben für den Spielablauf", (60, 62), 18, HELLGRAU)
        if self.frage["typ"] == "likert":
            text(f, "Wie sehr stimmst du dieser Aussage zu?", (BREITE // 2, 190), 22, HELLGRAU,
                 zentriert=True)
        textblock(f, self.frage["text"], (160, 240), BREITE - 320, 32, WEISS, fett=True)
        if self.frage["typ"] == "zahl":
            feld = pygame.Rect(BREITE // 2 - 120, 390, 240, 64)
            pygame.draw.rect(f, WEISS, feld, border_radius=8)
            cursor = "|" if int(time.time() * 2) % 2 == 0 else ""
            text(f, self.eingabe + cursor, feld.center, 34, SCHWARZ, zentriert=True)
            if self.fehler:
                text(f, self.fehler, (BREITE // 2, 570), 20, (255, 120, 120), zentriert=True)
        if self.frage["typ"] == "likert":
            text(f, "1 = " + fb.LIKERT_ENDEN[0], (BREITE // 2 - 400, 520), 18, HELLGRAU)
            r = text(f, "5 = " + fb.LIKERT_ENDEN[1], (0, -100), 18, HELLGRAU)  # nur Breite messen
            text(f, "5 = " + fb.LIKERT_ENDEN[1], (BREITE // 2 + 400 - r.w, 520), 18, HELLGRAU)
        for k in self.knoepfe():
            k.zeichnen(f)
        if self.nr > 0:
            self.zurueck.zeichnen(f)
        text(f, "Tastatur: Zahlen / J / N / Enter", (BREITE - 330, HOEHE - 40), 16, GRAU)

    def bot(self, rng):
        """Plausible Zufallsantworten, grob wie in 01_survey_simulieren.py."""
        typ, sp = self.frage["typ"], self.frage["spalte"]
        if sp == "alter":
            wert = int(np.clip(rng.normal(48, 17), 18, 88))
        elif sp in ("vorrat_tage", "wasser_tage"):
            wert = round(float(np.clip(rng.gamma(2, 1.5), 0, 21)), 1)
        elif sp == "bargeld":
            wert = int(rng.choice([1, 1, 2, 2, 3, 4]))
        elif typ == "janein":
            wert = int(rng.random() < {"kinder": 0.3, "auto": 0.75, "erfahrung": 0.2,
                                     "medikamente": 0.3, "heizung_ohne_strom": 0.15,
                                     "kanal_batterieradio": 0.5, "vorsorge_hausapotheke": 0.6,
                                     "vorsorge_powerbank": 0.4}[sp])
        else:
            wert = int(np.clip(round(rng.normal(3.1, 0.9)), 1, 5))
        self.beantworten(wert)


# ===========================================================================
# Szene 3: Einführung ins Szenario
# ===========================================================================
class Einfuehrung:
    def __init__(self, app):
        self.app = app
        self.los = Knopf((BREITE // 2 - 150, 600, 300, 60), "Spiel starten", True, "Enter", GRUEN)

    def ereignis(self, e):
        if self.los.getroffen(e) or (e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN):
            self.app.wechsel(Spiel(self.app))

    def update(self, dt):
        pass

    def zeichnen(self, f):
        f.fill(SCHWARZ)
        beginn = (sz.START_UHRZEIT) % 24
        text(f, f"Dienstag, {beginn}:00 Uhr, Januar.", (BREITE // 2, 140), 40, WEISS, True, zentriert=True)
        absaetze = [
            "Du bist zu Hause, draußen ist es noch dunkel. Plötzlich geht das Licht aus, der "
            "Kühlschrank verstummt, die Heizung bleibt kalt. Im ganzen Viertel sind die Fenster dunkel.",
            "Du siehst dein Haus in der Mitte und die acht Häuser deiner Nachbarn darum herum. "
            "Wenn ein Auto vor einem Haus fehlt, sind die Nachbarn losgefahren.",
            "Rechts siehst du die Uhr, dein Handynetz, Bargeld, Vorräte, Temperatur, die Warn-App "
            "und das Radio. Geschäfte haben ihre normalen Öffnungszeiten, aber nur wenige haben Notstrom.",
            "In jeder Spielstunde entscheidest du, was du in der nächsten Stunde tust. "
            "Es gibt keine richtigen oder falschen Antworten. Entscheide so, wie du dich "
            "wirklich verhalten würdest.",
            "Tasten 1–6 oder Mausklick.",
        ]
        y = 220
        for a in absaetze:
            y = textblock(f, a, (220, y), BREITE - 440, 22, HELLGRAU) + 14
        self.los.zeichnen(f)

    def bot(self, rng):
        self.app.wechsel(Spiel(self.app))


# ===========================================================================
# Szene 4: Das eigentliche Spiel
# ===========================================================================
SPIELFELD = pygame.Rect(20, 20, 700, 540)   # links: Nachbarschaft
SEITE = pygame.Rect(740, 20, 440, 540)      # rechts: Uhr, Vorräte, Warnung
UEBERGANG_S = 1.1                           # Dauer der Animation zwischen zwei Stunden


def himmelsfarbe(stunde_am_tag):
    """Nachts dunkelblau, tagsüber hellblau, dazwischen weicher Übergang (1,5 h).
    Hell ist es wie im ABM zwischen tag_von_uhr und tag_bis_uhr (Januar: 8–17 Uhr)."""
    von, bis = sz.TEMP["tag_von_uhr"], sz.TEMP["tag_bis_uhr"]
    hell = min(1.0, max(0.0, min(stunde_am_tag - (von - 1), bis - stunde_am_tag) / 1.5))
    nacht, tag = np.array((15, 20, 45)), np.array((140, 180, 220))
    return tuple(int(c) for c in nacht + (tag - nacht) * hell), hell


# Gesamtreaktion nach der ersten Warnung. Gleicher Wortlaut wie RK01–RK03 im
# Online-Fragebogen (survey/fragebogen.md), nur in Du-Form und in der Gegenwart.
# Wert = (reaktion, reaktion_detail) wie in daten/game_long.csv.
REAKTION_OPTIONEN = [
    ("Ich tue gezielt das Nötige: gut versorgt zu Hause bleiben oder gezielt besorgen, was fehlt.",
     ("adaptiv", "")),
    ("Ich suche zuerst weitere Informationen, bevor ich etwas unternehme.", ("informieren", "")),
    ("Ich warte erst einmal ab, wie sich die Lage entwickelt.", ("abwarten", "")),
    ("Ich besorge so viel wie möglich, solange es noch etwas gibt.", ("maladaptiv", "horten")),
    ("Ich versuche, nicht weiter daran zu denken.", ("maladaptiv", "verdraengen")),
]


class Spiel:
    def __init__(self, app):
        self.app = app
        a = app.antworten
        self.stand = sz.Spielstand(bedingung=app.bedingung, hat_auto=bool(a["auto"]),
                                   vorrat_tage=float(a["vorrat_tage"]),
                                   braucht_medikamente=bool(a["medikamente"]),
                                   hat_kinder=bool(a["kinder"]),
                                   heizung_ohne_strom=bool(a["heizung_ohne_strom"]),
                                   hat_radio=bool(a.get("kanal_batterieradio", 1)),
                                   bargeld_euro=float(fb.BARGELD_KLASSENMITTE.get(a.get("bargeld"), 0)),
                                   wasser_tage=float(a.get("wasser_tage", 0)),
                                   hat_hausapotheke=bool(a.get("vorsorge_hausapotheke", 0)),
                                   hat_powerbank=bool(a.get("vorsorge_powerbank", 0)))
        n = len(sz.ENTSCHEIDUNGEN)
        b, l, y = 180, 12, 640
        x0 = (BREITE - (n * b + (n - 1) * l)) // 2
        self.knoepfe = [Knopf((x0 + i * (b + l), y, b, 70), sz.BESCHRIFTUNG[w], w, str(i + 1),
                              GRUEN if w == "abwarten" else BLAU)
                        for i, w in enumerate(sz.ENTSCHEIDUNGEN)]
        self.uebergang = 0.0          # > 0, solange die Animation läuft
        self.neu_weg = []             # Nachbarn, die in dieser Stunde losfahren
        self.letzte_wahl = None
        self.bereit_seit = None       # Zeitpunkt, ab dem die Knöpfe aktiv sind
        # Reaktionsfrage: einmal, sobald die Warnung zum ersten Mal zu sehen ist
        self.reaktion = ("", "")      # (reaktion, reaktion_detail); leer = noch nicht gefragt
        self.frage_offen = False
        self.reaktion_knoepfe = [Knopf((SPIELFELD.x + 40, 150 + i * 72, BREITE - 2 * (SPIELFELD.x + 40), 60),
                                       txt, wert, str(i + 1), BLAU)
                                 for i, (txt, wert) in enumerate(REAKTION_OPTIONEN)]

    # --- Eingabe -------------------------------------------------------------
    def ereignis(self, e):
        if self.uebergang > 0 or self.bereit_seit is None:
            return  # während der Animation zählen keine Eingaben
        if self.frage_offen:
            for k in self.reaktion_knoepfe:
                if k.getroffen(e):
                    self.reaktion_beantworten(k.wert)
                    return
            return
        for k in self.knoepfe:
            if k.wert not in self.stand.gesperrt() and k.getroffen(e):
                self.waehlen(k.wert)
                return

    def reaktion_beantworten(self, wert):
        """Speichert die Gesamtreaktion. Sie gilt ab dieser Stunde für alle weiteren
        Zeilen (Reaktion als Zustand, wie im Modell). Danach startet die normale
        Entscheidung mit eigener Reaktionszeit."""
        rt = time.perf_counter() - self.bereit_seit
        self.reaktion = wert
        self.frage_offen = False
        self.app.logbuch.reaktion_merken(self.stand.stunde, wert, rt)
        self.bereit_seit = time.perf_counter()

    def waehlen(self, wahl):
        # Reaktionszeit = Zeit von „Knöpfe werden aktiv“ bis zur Eingabe.
        # Genauigkeit: etwa ein Bild (1/60 s), weil Ereignisse einmal pro Bild abgefragt werden.
        # Untergrenze 0,01 s: Menschen sind nie so schnell; nur der Bot im --schnell-Modus
        # könnte direkt nach der Reaktionsfrage 0,00 s erreichen (Prüfskript verlangt > 0).
        rt = max(0.01, time.perf_counter() - self.bereit_seit)
        self.app.logbuch.entscheidung(self.stand, wahl, rt, *self.reaktion)   # VOR dem Weiterrücken loggen
        vorher = self.stand.nachbarn_weg()
        self.stand.entscheiden(wahl, self.app.rng)
        self.app.logbuch.ergebnis(self.stand)
        self.stand.verlauf.append((self.stand.stunde - 1, wahl))
        nachher = self.stand.nachbarn_weg() if self.stand.stunde <= sz.STUNDEN_GESAMT else vorher
        reihenfolge = self.stand.bedingung["nachbarn_reihenfolge"]
        self.neu_weg = reihenfolge[vorher:nachher]
        self.letzte_wahl = wahl
        self.bereit_seit = None
        self.uebergang = 0.0 if self.app.schnell else UEBERGANG_S
        if self.uebergang == 0:
            self.stunde_fertig()

    def stunde_fertig(self):
        self.neu_weg = []
        if self.stand.vorbei():
            self.app.spiel_fertig(self.stand)

    # --- Animation -----------------------------------------------------------
    def update(self, dt):
        if self.uebergang > 0:
            self.uebergang -= dt
            if self.uebergang <= 0:
                self.uebergang = 0
                self.stunde_fertig()
        elif self.bereit_seit is None and not self.stand.vorbei():
            # Erst NACH dem Zeichnen des neuen Zustands startet die Reaktionszeit
            self.bereit_seit = time.perf_counter()
            if self.stand.warnung() and self.reaktion == ("", ""):
                self.frage_offen = True   # erste Warnung: zuerst die Reaktionsfrage
            self.app.vielleicht_screenshot(self)

    # --- Zeichnen ------------------------------------------------------------
    def zeichnen(self, f):
        f.fill(DUNKEL)
        self.zeichne_nachbarschaft(f)
        self.zeichne_seite(f)
        # Rückmeldung und Frage
        if self.stand.meldung:
            text(f, self.stand.meldung, (40, 575), 19, HELLGRAU)
        frage = "Was tust du in der nächsten Stunde?" if self.uebergang == 0 else "Eine Stunde vergeht ..."
        text(f, frage, (BREITE // 2, 612), 24, WEISS, True, zentriert=True)
        # Gesperrt: Tanken ohne Auto, Geschäfte außerhalb der Öffnungszeit (wie im ABM).
        # Der Grund steht klein im Knopf. Apotheke/Arzt hat nachts Notdienst.
        gesperrt = self.stand.gesperrt(min(self.stand.stunde, sz.STUNDEN_GESAMT))
        for k in self.knoepfe:
            k.zeichnen(f, aktiv=self.uebergang == 0 and k.wert not in gesperrt and not self.frage_offen,
                       gewaehlt=(self.uebergang > 0 and k.wert == self.letzte_wahl))
            hinweis = gesperrt.get(k.wert)
            if k.wert == "apotheke_arzt" and self.stand.oeffnung(k.wert) == "notdienst":
                hinweis = "nur Notdienst"
            if hinweis:
                text(f, hinweis, (k.rect.centerx, k.rect.bottom - 17), 14, HELLGRAU, zentriert=True)
        if self.frage_offen:
            self.zeichne_reaktionsfrage(f)

    def zeichne_reaktionsfrage(self, f):
        """Halbtransparente Ebene über dem Spiel mit der Frage nach der Gesamtreaktion."""
        schleier = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
        schleier.fill((15, 18, 25, 225))
        f.blit(schleier, (0, 0))
        text(f, "Die Warn-App meldet eine amtliche Warnung.", (BREITE // 2, 60), 26, WEISS, True,
             zentriert=True)
        text(f, "Welche Aussage beschreibt am besten, wie du jetzt insgesamt reagierst?",
             (BREITE // 2, 102), 22, HELLGRAU, zentriert=True)
        for k in self.reaktion_knoepfe:
            k.zeichnen(f)

    def zeichne_nachbarschaft(self, f):
        # Während des Übergangs läuft die Uhr sichtbar weiter
        fortschritt = 1 - self.uebergang / UEBERGANG_S if self.uebergang > 0 else 1.0
        h_tag = (self.stand.tageszeit_stunde() - (1 - fortschritt)) % 24
        himmel, hell = himmelsfarbe(h_tag)
        pygame.draw.rect(f, himmel, SPIELFELD, border_radius=12)
        alt = f.get_clip()
        f.set_clip(SPIELFELD)
        # Sterne bei Nacht
        if hell < 0.3:
            sr = np.random.default_rng(7)
            for _ in range(40):
                x, y = SPIELFELD.x + sr.integers(SPIELFELD.w), SPIELFELD.y + sr.integers(120)
                pygame.draw.circle(f, (200, 200, 220), (int(x), int(y)), 1)
        # Straßen
        strasse = (60, 60, 68)
        for y in (SPIELFELD.y + 205, SPIELFELD.y + 375):
            pygame.draw.rect(f, strasse, (SPIELFELD.x, y, SPIELFELD.w, 26))
        # 3×3 Häuser: Mitte = du, Rest = 8 Nachbarn (Moore-Nachbarschaft)
        weg = set(self.stand.bedingung["nachbarn_reihenfolge"][:self.stand.nachbarn_weg()])
        if self.uebergang > 0:
            weg -= set(self.neu_weg)   # die fahren gerade erst los
        nachbar_nr = 0
        for zeile in range(3):
            for spalte in range(3):
                x = SPIELFELD.x + 40 + spalte * 220
                y = SPIELFELD.y + 60 + zeile * 170
                if zeile == 1 and spalte == 1:
                    self.zeichne_haus(f, x, y, du=True, auto_da=self.stand.hat_auto and self.stand.zuhause,
                                      hell=hell, fahrt=0)
                    continue
                n = nachbar_nr
                nachbar_nr += 1
                fahrt = fortschritt if (self.uebergang > 0 and n in self.neu_weg) else 0
                self.zeichne_haus(f, x, y, du=False, auto_da=n not in weg, hell=hell, fahrt=fahrt)
        # Lautsprecherwagen (Nachtrag 10): fährt in dieser Stunde durch die obere Straße
        h_jetzt = min(self.stand.stunde, sz.STUNDEN_GESAMT)
        if "lautsprecher" in self.stand.kanaele.get(h_jetzt, set()):
            wx, wy = SPIELFELD.x + 470, SPIELFELD.y + 196
            pygame.draw.rect(f, (235, 235, 235), (wx, wy, 86, 34), border_radius=6)
            pygame.draw.rect(f, (200, 40, 40), (wx, wy + 20, 86, 5))
            pygame.draw.polygon(f, (90, 90, 90), [(wx + 30, wy), (wx + 22, wy - 12), (wx + 50, wy - 12), (wx + 42, wy)])
            for i in range(3):                       # Schallbögen
                pygame.draw.arc(f, WEISS, (wx + 46 + i * 8, wy - 22 - i * 4, 14 + i * 8, 22 + i * 8), -1.0, 1.0, 2)
            for rx in (wx + 16, wx + 70):
                pygame.draw.circle(f, (25, 25, 25), (rx, wy + 34), 7)
        f.set_clip(alt)
        text(f, f"Nachbarn unterwegs: {self.stand.nachbarn_weg()} von {sz.N_NACHBARN}",
             (SPIELFELD.x + 14, SPIELFELD.bottom - 30), 18, WEISS, True)
        # Akutes Ereignis als orangefarbenes Banner oben im Spielfeld
        if self.stand.akuter_bedarf(min(self.stand.stunde, sz.STUNDEN_GESAMT)):
            banner = pygame.Rect(SPIELFELD.x + 10, SPIELFELD.y + 10, SPIELFELD.w - 20, 34)
            pygame.draw.rect(f, ORANGE, banner, border_radius=8)
            text(f, "Notfall: " + self.stand.akut_text(), (banner.x + 12, banner.y + 7), 18,
                 SCHWARZ, True)

    def zeichne_haus(self, f, x, y, du, auto_da, hell, fahrt):
        wand = (190, 170, 140) if not du else (210, 120, 90)
        wand = tuple(int(c * (0.45 + 0.55 * hell)) for c in wand)
        pygame.draw.polygon(f, tuple(int(c * 0.7) for c in wand), [(x - 8, y + 30), (x + 55, y - 15), (x + 118, y + 30)])
        # Frost sichtbar machen: Raureif auf dem Dach, sobald es draußen ≤ 0 °C hat.
        # Normaler Nachtfrost (um 0 °C) = dünner Streifen; Kältewelle = dicker Streifen
        # plus Eiszapfen an der Dachkante.
        h = min(self.stand.stunde, sz.STUNDEN_GESAMT)
        if self.stand.aussentemperatur(h) <= 0:
            reif = tuple(int(c * (0.55 + 0.45 * hell)) for c in (225, 235, 245))
            dick = 6 if self.stand.kaeltewelle(h) else 2
            pygame.draw.lines(f, reif, False, [(x - 8, y + 30), (x + 55, y - 15), (x + 118, y + 30)], dick)
        pygame.draw.rect(f, wand, (x, y + 30, 110, 75))
        if self.stand.kaeltewelle(h):
            # Kältewelle: Eiszapfen unter der Dachkante
            reif = tuple(int(c * (0.55 + 0.45 * hell)) for c in (225, 235, 245))
            for ex in range(x + 2, x + 110, 14):
                laenge = 6 + (ex * 7) % 9
                pygame.draw.polygon(f, reif, [(ex, y + 30), (ex + 5, y + 30), (ex + 2, y + 30 + laenge)])
        # Fenster: ohne Strom dunkel, nachts flackert bei manchen eine Kerze
        # Fenster: ohne Strom kein Licht, nachts also ganz dunkel
        for fx in (x + 14, x + 68):
            farbe = (25, 28, 40) if hell < 0.5 else (90, 110, 130)
            pygame.draw.rect(f, farbe, (fx, y + 45, 28, 24))
        pygame.draw.rect(f, (80, 55, 40), (x + 46, y + 70, 20, 35))
        if du:
            text(f, "DU", (x + 55, y + 8), 18, WEISS, True, zentriert=True)
        # Auto in der Einfahrt; beim Losfahren rollt es nach rechts aus dem Bild
        if auto_da:
            ax = x + 122 + int(fahrt * 500)
            farbe = (180, 50, 50) if du else (70, 90, 160)
            pygame.draw.rect(f, farbe, (ax, y + 80, 62, 22), border_radius=6)
            pygame.draw.rect(f, farbe, (ax + 10, y + 68, 38, 16), border_radius=5)
            for rx in (ax + 12, ax + 50):
                pygame.draw.circle(f, SCHWARZ, (rx, y + 104), 7)
            if fahrt > 0:
                pygame.draw.circle(f, GELB, (ax + 62, y + 88), 4)  # Scheinwerfer
        elif not du:
            text(f, "weg", (x + 140, y + 85), 16, HELLGRAU)

    def zeichne_seite(self, f):
        s = self.stand
        pygame.draw.rect(f, PANEL, SEITE, border_radius=12)
        x, y = SEITE.x + 22, SEITE.y + 18
        h = min(s.stunde, sz.STUNDEN_GESAMT)
        tag, uhr = s.uhrzeit(h)
        text(f, tag, (x, y), 22, HELLGRAU)
        text(f, uhr, (x, y + 26), 64, WEISS, True)
        text(f, f"Stunde {h} von {sz.STUNDEN_GESAMT} ohne Strom", (x, y + 100), 19, HELLGRAU)
        # Rechts neben der Uhr: Handynetz und Bargeld (Logik-Check: Netz fällt gestuft aus,
        # Kartenzahlung braucht Netz, Geldautomaten gehen ohne Strom nicht)
        rechts = SEITE.right - 22
        netz_txt, netz_farbe = ("Netz", GRUEN) if s.netz(h) else ("kein Netz", ROT)
        netz_txt = f"Akku {s.akku * 100:.0f} %  ·  {netz_txt}"
        text(f, netz_txt, (rechts - schrift(18).size(netz_txt)[0], y + 40), 18, netz_farbe, True)
        for i in range(4):                       # Balken-Symbol: voll oder durchgestrichen
            bh = 6 + 5 * i
            farbe_b = netz_farbe if s.netz(h) else GRAU
            pygame.draw.rect(f, farbe_b, (rechts - 46 + i * 12, y + 32 - bh, 8, bh))
        geld = f"Bargeld: {s.bargeld_euro:.0f} €"
        text(f, geld, (rechts - schrift(18).size(geld)[0], y + 68), 18, WEISS)
        # Balken: Vorräte, Wasser, Tank, Medikamente, Temperatur (kompakt, damit alles passt)
        y += 132

        def balken(name, wert, maximum, beschriftung, farbe, namensfarbe=WEISS):
            nonlocal y
            text(f, name, (x, y), 17, namensfarbe)
            text(f, beschriftung, (SEITE.right - 22 - schrift(17).size(beschriftung)[0], y), 17, WEISS)
            pygame.draw.rect(f, DUNKEL, (x, y + 22, SEITE.w - 44, 10), border_radius=5)
            anteil = max(0.0, min(1.0, wert / maximum))
            pygame.draw.rect(f, farbe, (x, y + 22, int((SEITE.w - 44) * anteil), 10), border_radius=5)
            y += 40

        v = s.vorrat_tage
        balken("Essen", v, 7, f"{v:.1f} Tage".replace(".", ","), ROT if v < 1 else GRUEN)
        # Trinkwasser: solange Wasser aus der Leitung kommt, wird der Vorrat nicht gebraucht
        w = s.wasser_tage
        if s.leitungswasser(h):
            balken("Trinkwasser  ·  Leitung läuft", w, 7, f"{w:.1f} Tage".replace(".", ","), BLAU)
        else:
            balken("Trinkwasser  ·  Leitung trocken!", w, 7, f"{w:.1f} Tage".replace(".", ","),
                   ROT if w < 1 else BLAU, namensfarbe=ORANGE)
        if s.hat_auto:
            balken("Tank", s.tank_prozent, 100, f"{s.tank_prozent:.0f} %", ORANGE)
        else:
            text(f, "Kein Auto im Haushalt", (x, y), 17, HELLGRAU)
            y += 26
        if s.braucht_medikamente:
            m = s.medikamente_tage
            balken("Medikamente", m, 7, f"{m:.1f} Tage".replace(".", ","), ROT if m < 1 else GRUEN)
        # Temperatur: innen als Balken (Farbe nach den Schwellen des Modells: ab 16 °C
        # unkritisch, 12–16 °C kühl, unter 12 °C kalt), draußen immer als Zahl daneben.
        t = s.raumtemperatur()
        farbe = {"warm": BLAU, "kuehl": ORANGE, "kalt": ROT}[s.temperatur_stufe(t)]
        heiz = "  (Holzofen)" if s.heizung_ohne_strom else ""
        aussen = s.aussentemperatur(h)
        frost = "  Frost!" if aussen <= 0 else ""
        # Eine Zeile für beide Werte, damit die Warn-App darunter Platz behält
        balken(f"Innen{heiz}  ·  draußen {aussen:.0f} °C{frost}".replace("-", "−"), t - 5, 17,
               f"{t:.0f} °C".replace("-", "−"), farbe,
               namensfarbe=(170, 210, 255) if aussen <= 0 else WEISS)
        # Warn-App
        y += 6
        box = pygame.Rect(x, y, SEITE.w - 44, min(130, SEITE.bottom - y - 60))
        kanal = s.warnkanal(h)
        if kanal:
            # Die Warnung kommt über die App (braucht Netz) oder über das Radio
            rot = 170 + int(30 * math.sin(time.time() * 4))
            pygame.draw.rect(f, (rot, 35, 35), box, border_radius=10)
            titel = {"app": "! Warn-App", "radio": "! Warnung im Radio", "autoradio": "! Warnung im Autoradio",
                     "lautsprecher": "! Lautsprecherwagen"}[kanal]
            text(f, titel, (box.x + 12, box.y + 8), 18, WEISS, True)
            textblock(f, sz.WARNTEXT, (box.x + 12, box.y + 32), box.w - 24, 15, WEISS)
        else:
            pygame.draw.rect(f, DUNKEL, box, border_radius=10)
            text(f, "Warn-App", (box.x + 12, box.y + 8), 18, HELLGRAU, True)
            if not s.netz(h):
                leer = "Kein Netz: Die App empfängt nichts."
            elif s.akku <= 0:
                leer = "Handy-Akku leer."
            else:
                leer = "Keine aktuellen Warnungen."
            text(f, leer, (box.x + 12, box.y + 40), 17, GRAU)
        # Radio: eigenes Gerät ohne Steckdose, oder im Auto (nach einer Fahrt / bewusst)
        if s.radio_hoeren(h):
            meldung = sz.radiomeldung(h, kaeltewelle=bool(s.kaeltewelle(h)))
            if not s.hat_radio:
                meldung = "Im Auto: " + meldung
        elif s.hat_auto:
            meldung = "Kein Radio im Haus. Nachrichten hörst du nur im Auto."
        else:
            meldung = "Kein Radio ohne Steckdose im Haushalt: Du hörst keine Nachrichten."
        textblock(f, meldung, (x, box.bottom + 12), SEITE.w - 44, 16, HELLGRAU)

    def bot(self, rng):
        if self.bereit_seit is not None and self.uebergang == 0:
            if self.frage_offen:
                self.reaktion_beantworten(self.app.bot_reaktion(self.stand))
            else:
                self.waehlen(self.app.bot_entscheidung(self.stand, self.reaktion))


# ===========================================================================
# Szene 5: Ende und Rückmeldung
# ===========================================================================
class Ende:
    def __init__(self, app, stand):
        self.app, self.stand = app, stand
        self.vergleich = self.vergleich_simuliert()
        self.schliessen = Knopf((BREITE // 2 - 120, HOEHE - 110, 240, 60), "Beenden", True, "Enter", GRUEN)

    def vergleich_simuliert(self):
        """Anteil der SIMULIERTEN Spieler, die bis zur selben Stunde gehandelt hatten."""
        pfad = PROJEKT / "daten" / "game_long.csv"
        if not pfad.exists():
            return None
        import pandas as pd
        g = pd.read_csv(pfad, keep_default_na=False)
        erste = g[g.handeln == 1].groupby("person").stunde.min()
        n = g.person.nunique()
        h = self.app.logbuch.meta.get("erste_handlung_stunde")
        if h is None:
            return n, h, (erste.count() / n)
        return n, h, ((erste <= h).sum() / n)

    def ereignis(self, e):
        if self.schliessen.getroffen(e) or (e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN):
            self.app.laeuft = False

    def update(self, dt):
        pass

    def zeichnen(self, f):
        f.fill(DUNKEL)
        s, meta = self.stand, self.app.logbuch.meta
        titel = "Der Strom ist wieder da." if s.zuhause else "Du hast das Gebiet verlassen."
        text(f, titel, (BREITE // 2, 90), 44, WEISS, True, zentriert=True)
        y = 170
        h1 = meta.get("erste_handlung_stunde")
        if h1:
            zeile = (f"Du hast zum ersten Mal in Stunde {h1} gehandelt "
                     f"({sz.BESCHRIFTUNG[meta['erste_handlung']]}).")
        else:
            zeile = "Du bist die ganzen 72 Stunden zu Hause geblieben und hast abgewartet."
        y = textblock(f, zeile, (180, y), BREITE - 360, 24, WEISS) + 10
        if self.vergleich:
            n, h, anteil = self.vergleich
            if h:
                z = (f"Zum Vergleich: Von {n} SIMULIERTEN Spielern hatten bis Stunde {h} "
                     f"{anteil:.0%} gehandelt.")
            else:
                z = f"Zum Vergleich: {anteil:.0%} von {n} SIMULIERTEN Spielern handelten innerhalb von 72 h."
            y = textblock(f, z + " (Künstliche Daten aus 01_survey_simulieren.py, keine echten Menschen.)",
                          (180, y), BREITE - 360, 20, HELLGRAU) + 20
        warn = s.bedingung["warnung_ab"]
        bed = (f"Deine Spielbedingung: Warnung {'ab Stunde ' + str(warn) if warn else 'kam nie'}, "
               f"Nachbarn fuhren {s.bedingung['nachbarn_tempo']} los. Andere Spielerinnen und Spieler "
               f"bekommen zufällig andere Bedingungen. So kann man die Wirkung von Warnung und "
               f"Nachbarn statistisch trennen.")
        y = textblock(f, bed, (180, y), BREITE - 360, 20, HELLGRAU) + 20
        handlungen = [(h, w) for h, w in s.verlauf if w != "abwarten"]
        text(f, "Deine Handlungen:", (180, y), 20, WEISS, True)
        y += 30
        for h, w in handlungen[:8]:
            tag, uhr = s.uhrzeit(h)
            text(f, f"Stunde {h:2d}  ({tag}, {uhr})  –  {sz.BESCHRIFTUNG[w]}", (200, y), 19, HELLGRAU)
            y += 26
        if not handlungen:
            text(f, "keine", (200, y), 19, HELLGRAU)
        rel = self.app.logbuch.prefix.relative_to(PROJEKT)
        text(f, f"Gespeichert: {rel}_*.csv", (BREITE // 2, HOEHE - 140), 17, GRAU, zentriert=True)
        self.schliessen.zeichnen(f)

    def bot(self, rng):
        self.app.laeuft = False


# ===========================================================================
# Die App: Fenster, Hauptschleife, Szenenwechsel
# ===========================================================================
class App:
    def __init__(self, args):
        self.args = args
        self.schnell = args.schnell
        self.rng = np.random.default_rng(args.seed)
        self.logbuch = Logbuch(test=args.bot)
        self.bedingung = sz.ziehe_bedingung(self.rng)
        self.antworten = None
        self.teilnahmecode = None     # aus dem Online-Survey; None = Demo-Modus
        self.laeuft = True
        self.screenshot_gemacht = False
        self.bot_u = None
        self.szene = Einwilligung(self)

    def wechsel(self, szene):
        self.szene = szene

    def code_fertig(self, code):
        """Nach der Codeeingabe (code = None heißt Demo) kommen die Spielangaben."""
        self.teilnahmecode = code
        self.wechsel(Fragebogen(self))

    def fragebogen_fertig(self, antworten):
        self.antworten = antworten
        self.logbuch.sitzung_beginnen(self.teilnahmecode, antworten, self.bedingung)
        self.wechsel(Einfuehrung(self))

    def spiel_fertig(self, stand):
        self.logbuch.abschliessen(regulaer=True)
        self.wechsel(Ende(self, stand))

    def vielleicht_screenshot(self, spiel):
        """Für die README: Bild des Spielfelds in einer bestimmten Stunde."""
        a = self.args
        if a.screenshot and not self.screenshot_gemacht and spiel.stand.stunde == a.bei_stunde:
            spiel.zeichnen(self.fenster)
            pygame.image.save(self.fenster, a.screenshot)
            self.screenshot_gemacht = True
            print("Screenshot gespeichert:", a.screenshot)

    # ------------------------------------------------------------------------
    # Bot (nur für Tests): verhält sich wie ein simulierter Spieler aus 01, mit den
    # "wahren" Parametern aus daten/wahre_parameter.json. Kein Modell eines Menschen.
    # ------------------------------------------------------------------------
    def _bot_merkmale(self, stand, reaktion=("", "")):
        """Prädiktoren für die Modelle des Bots. Gibt (x, w) zurück."""
        w = json.loads((PROJEKT / "daten" / "wahre_parameter.json").read_text())
        a = self.antworten
        if self.bot_u is None:
            self.bot_u = self.rng.normal(0, w["sd_person"])
            # Personenmerkmale, die im Spiel nicht abgefragt werden (kommen sonst aus dem
            # Survey): der Bot zieht sie einmal zufällig, grob in der Größenordnung von 01.
            self.bot_person = {"bedrohung": float(self.rng.normal(0, 1)),
                               "bewaeltigung": float(self.rng.normal(0, 1)),
                               "furcht_c": float(self.rng.normal(0, 0.7)),
                               "beachten_c": float(self.rng.normal(0, 1)),
                               "alter": int(np.clip(self.rng.normal(48, 17), 18, 88))}
        bp = self.bot_person
        r, detail = reaktion
        x = {"Intercept": 1.0, "log_stunde": np.log(stand.stunde), "warnung": stand.warnung(),
             "nachbarn": stand.nachbarn_anteil(), "umwelt": 0.0,
             "warnkanal_app": float(stand.warnkanal() == "app"),   # Radio hat keinen eigenen Koeffizienten
             "bedrohung": bp["bedrohung"], "bewaeltigung": bp["bewaeltigung"],
             "bedrohung_x_bewaeltigung": bp["bedrohung"] * bp["bewaeltigung"],
             "furcht_c": bp["furcht_c"],
             "warnung_x_beachten": stand.warnung() * bp["beachten_c"],
             "vorrat_tage": a["vorrat_tage"], "kinder": a["kinder"], "auto": a["auto"],
             "alter_10": bp["alter"] / 10, "medikamente": a["medikamente"],
             "heizung_ohne_strom": a["heizung_ohne_strom"],
             # Reaktionszustand als Dummies (Referenz adaptiv; leer = noch nicht gefragt -> 0)
             "reaktion_informieren": float(r == "informieren"),
             "reaktion_abwarten": float(r == "abwarten"),
             "reaktion_horten": float(r == "maladaptiv" and detail == "horten"),
             "reaktion_verdraengen": float(r == "maladaptiv" and detail == "verdraengen")}
        # Alles, was das Spiel nicht kennt (Vertrauen, Pflege, slot …), zählt als 0.
        return x, w

    @staticmethod
    def _linear(koeff, x):
        return sum(wert * x.get(name, 0.0) for name, wert in koeff.items())

    def bot_reaktion(self, stand):
        """Gesamtreaktion des Bots: multinomiales Logit (Referenz adaptiv) wie in 01."""
        x, w = self._bot_merkmale(stand)
        reaktionen = ["adaptiv"] + list(w["reaktion"])
        nutzen = np.array([0.0] + [self._linear(w["reaktion"][r], x) for r in reaktionen[1:]])
        p = np.exp(nutzen - nutzen.max())
        r = str(self.rng.choice(reaktionen, p=p / p.sum()))
        if r != "maladaptiv":
            return (r, "")
        horten = self.rng.random() < w["reaktion_detail"]["horten"]
        return ("maladaptiv", "horten" if horten else "verdraengen")

    def bot_entscheidung(self, stand, reaktion=("", "")):
        """Handelt der Bot in dieser Stunde, und wenn ja, wohin?"""
        x, w = self._bot_merkmale(stand, reaktion)
        eta = self._linear(w["handeln"], x) + w["game_verschiebung"] + self.bot_u
        # Link-Funktion: cloglog (diskretes Hazardmodell), ältere Dateien logistisch
        if w.get("link") == "cloglog":
            p_handeln = 1 - np.exp(-np.exp(eta))
        else:
            p_handeln = 1 / (1 + np.exp(-eta))
        # Offener Akutfall (ohne Notruf): wie im ABM ein Notfall, der nicht wartet
        notfall = bool(stand.akuter_bedarf() and stand.notruf_stunde is None)
        if not notfall and self.rng.random() >= p_handeln:
            return "abwarten"
        # einkaufen = Referenz (Nutzen 0), ausser es ist gerade geschlossen
        nutzen = [-np.inf if "einkaufen" in stand.gesperrt() else 0.0]
        for akt in sz.ENTSCHEIDUNGEN[2:]:
            k = w["aktion"].get(akt)
            # Verfügbarkeit wie im Spiel: kein Auto, geschlossen (Öffnungszeiten)
            if k is None or akt in stand.gesperrt():
                nutzen.append(-np.inf)
            else:
                bonus = 0.0
                if notfall and akt in ("apotheke_arzt", "anlaufstelle"):
                    bonus = 2.0          # wie akut_arzt_bonus im ABM
                if notfall and stand.bedingung.get("akut_schwer") and akt == "apotheke_arzt":
                    bonus = 0.0          # schwere Fälle: Notruf am Infopunkt
                nutzen.append(self._linear(k, x) + bonus)
        if notfall:
            nutzen[0] = -np.inf          # im Notfall nicht einkaufen
        p = np.exp(np.array(nutzen) - max(nutzen))
        return str(self.rng.choice(sz.ENTSCHEIDUNGEN[1:], p=p / p.sum()))

    def starten(self):
        pygame.init()
        self.fenster = pygame.display.set_mode((BREITE, HOEHE))
        pygame.display.set_caption("72 Stunden ohne Strom – Serious-Game-Prototyp")
        uhr = pygame.time.Clock()
        while self.laeuft:
            dt = uhr.tick(FPS) / 1000
            for e in pygame.event.get():
                if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                    self.laeuft = False
                else:
                    self.szene.ereignis(e)
            if self.args.bot and self.laeuft:
                self.szene.bot(self.rng)
            self.szene.update(dt)
            self.szene.zeichnen(self.fenster)
            pygame.display.flip()
        # Wer vorzeitig abbricht: Logs bleiben gültig (rechtszensiert), Meta vermerkt den Abbruch
        if not isinstance(self.szene, Ende):
            self.logbuch.abschliessen(regulaer=False)
        pygame.quit()
        print("Logs:", self.logbuch.prefix.relative_to(PROJEKT), "(…_code.csv, …_setup.csv, …_game_long.csv, …_verlauf.csv, …_meta.json)")


def main():
    p = argparse.ArgumentParser(description="72 Stunden ohne Strom – Serious-Game-Prototyp")
    p.add_argument("--bot", action="store_true", help="Bot spielt (Logs nach game/logs_test/)")
    p.add_argument("--schnell", action="store_true", help="ohne Animationen")
    p.add_argument("--screenshot", help="PNG-Datei für ein Bild des Spielfelds")
    p.add_argument("--bei-stunde", type=int, default=20, help="Stunde für den Screenshot")
    p.add_argument("--seed", type=int, default=None, help="Zufallsstartwert")
    App(p.parse_args()).starten()


if __name__ == "__main__":
    sys.exit(main())
