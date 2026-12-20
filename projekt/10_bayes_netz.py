"""
SCHRITT 10 – Bayes'sches Netz für das Lagebild (Modell Version 2)
=================================================================

Wozu?
-----
08_lagebild_bayes.py schätzt EINEN unbekannten Parameter (die soziale Ansteckung) laufend aus
Schlangenlängen. Ein Bayes'sches Netz (BN) beschreibt dagegen, wie MEHRERE Größen
zusammenhängen, und erlaubt Schlüsse in beide Richtungen:

  vorwärts   (Prognose):  "Kältewelle und späte Warnung – wie wahrscheinlich ist eine hohe
                            Deprivation (Y2), auch in der Randgruppe G1?"
  rückwärts  (Diagnose):  "Die Lagemeldungen zeigen lange Schlangen und wenig Gewarnte –
                            welche Stressoren liegen wahrscheinlich vor?"

Bezug zur Abteilung: inspiriert von ERIMap (Schneider, Halekotte, Comes, Lichte & Fiedrich 2025,
Reliability Engineering & System Safety 255, doi:10.1016/j.ress.2024.110640). Wir kennen davon
Titel und Kurzbeschreibung; nachgebaut wird nichts. Gemeinsam ist nur die Idee, Beobachtungen
in einer Krise über ein Bayes'sches Netz zu verarbeiten.

Was ist neu in Version 2 (20.12.2026)?
--------------------------------------
Das Netz lernt nicht mehr aus eigenen Gitter-Läufen, sondern aus den Läufen, die das
Modell Version 2 ohnehin schon gerechnet hat:

  Teil A  Design A (Hauptlauf, präregistriert, osf.io/kb58w): 192 Zellen = alle Kombinationen
          der Faktoren K (Kälte, 3 Stufen), W, H, N, M, A, S (je 2 Stufen), je 30 Läufe mit
          der synthetischen Bevölkerung von Sankt Augustin (56.060 Agenten, V2-Basis mit Netz
          der Bevölkerung, KRITIS, Kräfte-Pools). Zusammen 5.760 Läufe.
  Teil B  Modul B "Herdenschutz durch Vorsorge", Block A: Vorsorge-Anteil α 0–100 % in
          21 Stufen × Lage (R0 / alle an) × Verteilung (gleich / geklumpt), je 30 Läufe
          (2.520 Läufe). Arm 1: Die Randgruppe G1 behält ihren eigenen Vorsorgestand.

Warum diese Daten und keine neuen Läufe?
  (1) Sie sind ein vollständiger, randomisierter Versuchsplan: Jede Kombination der Ursachen
      kommt gleich oft vor. Für ein Netz, das Ursachen und Folgen trennen soll, ist das die
      beste denkbare Lerngrundlage (Leitfaden Abschnitt 8: BN als Meta-Modell eines ABM).
  (2) Sie sind versiegelt gerechnet worden (SHA-256 in validierung/*_versiegelt.sha256). Das
      Skript prüft die Prüfsumme; die Daten sind also genau die des Berichts.
  (3) Keine Rechenlast: Das ganze Skript ist reine Statistik.
  WICHTIG: Die Präregistrierung betrifft die Hypothesen H-A1/H-A2 und H-B1–B5. Dieses
  Bayes-Netz ist eine ERKUNDENDE Zusatzauswertung derselben Daten und nicht präregistriert.

Aufbau von Netz A (Schichten von Ursache zu Folge)
--------------------------------------------------
  1 Stressoren (Design A)   Kaelte keine/B1/streng · Warnung_spaet · Herde · Hilfe_schwach ·
                            Mobilfunk_weit · Wasserausfall · Winterkopplung (je nein/ja)
  2 Lagemeldungen           Warnung_erreicht (Anteil gewarnt nach 24 h), Schlangen
                            (Wartestunden an überlasteten Orten je Einwohner), Abreise
                            (Anteil abgereist), Rettungsdienst (Einsätze in 72 h)
  3 Versorgung              Versorgungsluecke (Anteil ≥ 12 h am Stück ohne Essen/Wasser)
  4 Folgen Stadt            Y1_Stadt (Anteil ≥ 12 h mit ≥ 2 gleichzeitigen Mängeln),
                            Y2_Stadt (Deprivations-Personenstunden je Person)
  5 Folgen Randgruppe       Y2_G1 (Y2 in G1: allein lebend ab 75 in Privathaushalten)
Warum die Lagemeldungen? Das sind Größen, die ein Krisenstab tatsächlich zählen kann
(Umfrage/App zur Warnung, Meldungen der Leuchttürme und Läden, Verkehrszählung, Leitstelle).
Die Stressoren dagegen kennt er oft nicht sicher (Wie stark ist das Herdenverhalten? Erreicht
die Warnung die Leute?). Genau dafür ist die Diagnose da.

Annahmen und ihre Begründung
----------------------------
Struktur von Hand + Datenprüfung [Leitfaden 3.1, 12.3 Nr. 6/7]
  Die Pfeile von Hand folgen dem Mechanismus in abm.py (Kommentar je Pfeil). PFLICHT sind nur
  Pfeile, die im Code als feste Regel wirken (z. B. Kälte ist Teil der Definition von Y1).
  Die übrigen sind Vorschläge: Eine Hill-Climbing-Suche mit BIC startet nur mit den
  Pflichtpfeilen und nimmt Vorschläge wie neue Pfeile nur auf, wenn die Daten sie stützen
  (nur von früheren in spätere Schichten; Grund für diesen Start in bic_suche()). Die Suche wird auf Bootstrap-
  Stichproben wiederholt; ins Netz kommt nur, was in ≥ 70 % der Wiederholungen auftaucht.
Bootstrap NACH ZELLEN geschichtet
  Die Zellen sind feste Versuchspunkte, nicht zufällig gezogen. Unsicher ist nur, was die
  30 Läufe je Zelle zeigen. Darum wird innerhalb jeder Zelle neu gezogen (geschichteter
  Bootstrap) – für Struktur und Tabellen.
Höchstens 4 Eltern je Knoten [L 3.5]; Dirichlet-Prior BDeu mit ESS = 5 [L 5.1/5.2], geprüft
  mit ESS 1/5/10. ESS = 5 heißt: so viel gleichverteiltes Vorwissen wie 5 Fallakten.
Diskretisierung [L 4]: Terzile (gleich viele Läufe je Stufe; es gibt keine fachliche
  Schwelle für "viel" Deprivation). Grenzen NUR aus den Lern-Daten jeder Falte.
  Ereignis der Prüfung: "hoch" = oberes Terzil (z. B. Y2_Stadt hoch). Das ist eine
  ANNAHME; die Schwellen in Stunden bzw. Prozent stehen in der Ausgabe und in den Grafiken.

Prüfung [L 6, 12.3]
-------------------
Zwei Arten der Kreuzvalidierung (je 5 Falten, alles Lernen in jeder Falte neu):
  * nach Seeds: Prüfläufe sind NEUE ABM-Läufe (andere Zufallszahlen) aus bekannten Zellen.
  * nach Zellen: Die Prüfzellen kommen beim Lernen GAR NICHT vor. Prüft, ob das Netz auf
    Kombinationen von Stressoren schließen kann, die nie simuliert wurden. Eine Tabelle
    "Häufigkeit je Kombination" kann das nicht (sie fällt auf die Grundrate zurück); ein
    Netz kann es, wenn seine Struktur stimmt. Das ist der eigentliche Prüfstein.
Gütemaße: Brier Skill Score (BSS gegen die Grundrate), Log-Score, AUC, Kalibrierungssteigung.
  Intervalle (90 %) aus einem Bootstrap ÜBER ZELLEN: Läufe einer Zelle sind fast gleich; sie
  als unabhängige Fälle zu zählen, würde die Intervalle künstlich schmal machen.
Vergleiche: Netz ergänzt, Netz von Hand, Tabelle direkt, additive logistische Regression
  (Haupteffekte, L2-regularisiert; ein starker, einfacher Konkurrent) und Grundrate.
Zwei Wissensstände: (a) Szenario bekannt (alle Stressoren), (b) nur die vier Lagemeldungen.
Diagnose: P(Stressor | Lagemeldungen) und P(Stressor | Lagemeldungen + Folgen), BSS gegen
  den Prior (Versuchsplan) je Stressor.
ABM-Prüfung ohne neue Läufe: Für JEDE der 192 Zellen wird die Vorhersage des Netzes aus der
  Zellen-Kreuzvalidierung (Zelle nicht gelernt) mit dem Anteil in ihren 30 ABM-Läufen
  verglichen (Wilson-Intervall).
G-Tests (bedingte Unabhängigkeit, Holm) mit Effektgröße CMI; Fallzahl je Tabellenzeile;
  direkte Effekte jedes Faktors im ABM (balancierter Versuchsplan = kausal) gegen das Netz.

Was die Prüfung zeigt (Lauf 20.12.2026, Daten von Design A und Modul B)
---------------------------------------------------------------------
- Siegel beider Datensätze geprüft: Die Daten sind die des Berichts. Laufzeit ≈ 2,5 min.
- Stufen "hoch" (oberes Terzil): Y1 Stadt > 10,9 %, Y2 Stadt > 34 h, Y2 G1 > 40,7 h.
  Ein einzelner Stressor bringt keine dieser Größen in "hoch"; das schaffen nur Kombinationen.
- Szenario bekannt, Kreuzvalidierung nach Seeds (BSS, 90-%-Intervall aus Zellen-Bootstrap):
  Netz ergänzt Y2 Stadt 0,95 [0,92; 0,98], Y2 G1 0,89, Y1 Stadt 0,83; Tabelle 0,96/0,93/0,89.
  Bei bekannten Kombinationen ist die Tabelle wie erwartet kaum zu schlagen.
- Neue Kombinationen (Kreuzvalidierung nach Zellen): Die Tabelle fällt auf 0, das Netz hält
  0,85 (Y2 Stadt), 0,83 (Y2 G1), 0,82 (Y1). Die additive logistische Regression ist noch
  besser (0,94/0,92/0,87; Netz − Logit −0,09 [−0,14; −0,05] für Y2). Das passt zum
  präregistrierten Befund von Design A (kein überproportionaler Compound-Effekt, H-A1/H-A2
  widerlegt): Die Stressoren wirken fast additiv, und ein additives Modell trifft das am besten.
- Nur Lagemeldungen bekannt: BSS 0,41 (Y2 Stadt), 0,43 (Y2 G1), 0,12 (Y1); Netz = Tabelle
  = Logit innerhalb der Intervalle. Y1 ist ein Kältemaß und aus Schlangen/Warnung kaum ablesbar.
- Diagnose aus den vier Lagemeldungen: Herde 0,97, späte Warnung 0,77, Mobilfunk 0,60,
  Wasser 0,27, Kälte 0,18; Nachbarschaftshilfe und Winter-Kopplungen 0 (sie hinterlassen
  in diesen Meldungen keine Spur; im ABM wirken sie auch auf Y1/Y2 kaum, siehe Varianz-
  zerlegung von Design A). Mit Versorgungslücke, Y1 und Y2 dazu: Kälte 1,00, Herde 1,00,
  Warnung 0,93, Wasser 0,87, Mobilfunk 0,65, Hilfe 0,08, Kopplungen 0,02.
- ABM-Prüfung je Zelle (Zelle nicht gelernt): Y2 Stadt 168 von 192 im Wilson-Intervall,
  mittlere Abweichung 5,5 Prozentpunkte (Logit 3,9). Einzelne Zellen verfehlt das Netz
  deutlich, z. B. Y1 hoch bei "K2 strenger Winter" (Netz 43 %, ABM 0 %), weil Y1 an der
  Kombination Kälte × Wasser hängt, die mit Terzil-Stufen verwischt.
- Ergänzte Pfeile (100 % der Bootstrap-Suchen): Warnung_spaet -> Y2 Stadt, Y2 G1 und
  Versorgungslücke (der Effekt der späten Warnung läuft NICHT über den Anteil Gewarnter nach
  24 h, der ist da längst aufgeholt), Wasserausfall -> Y2, Schlangen, Abreise; Herde ->
  Versorgungslücke; Schlangen -> Y2 G1. Entfernt: u. a. Kälte -> Rettungsdienst.
- G-Tests: 30 fehlende Kanten mit CMI ≥ 0,005 (höchstens 0,03 nats); das ist der Preis der
  Grenze von 4 Eltern und der Terzile. Sie sind in bayes_netz_unabhaengigkeit.csv aufgeführt.
- Modul B: Vorhersage P(Y2 G1 hoch | Vorsorge-Anteil, Lage) BSS 0,81 [0,73; 0,87] (= Tabelle).
  Unter "alle an" fällt das Risiko für G1 von 99 % (0–15 % Vorsorge) auf 7 % (80–100 %),
  obwohl G1 selbst nicht mehr vorsorgt: Herdenschutz, wie H-B1. Die Suche fand keinen
  direkten Pfeil Vorsorge -> Y2 G1; der Schutz läuft im Netz über die Nachbarschaftshilfe.

Grenzen
-------
- Statisches Netz: 72 h werden zu einem Zustand je Lauf. Das stündliche Update macht 08.
- Gelernt und geprüft an derselben simulierten Welt (interne Validierung).
- Die Stufen der Stressoren sind die von Design A; anderswo gilt das Netz nicht.
- Die Parameter des ABM selbst (z. B. Hilfe-Rate) sind fest; ihre Unsicherheit steckt in der
  Sensitivitätsanalyse der Validierung, nicht im Netz.

ALLE DATEN SIND SIMULIERT. Die Zahlen zeigen, wie die Methode funktioniert, nicht wie sich
echte Menschen oder Infrastrukturen verhalten.

Erzeugt in ergebnisse/ (mit --schnell Endung _rauchtest):
  bayes_netz_struktur.png, bayes_netz_inferenz.png, bayes_netz_kalibrierung.png,
  bayes_netz_modulb.png,
  bayes_netz_kalibrierung.csv (alle Gütemaße), bayes_netz_vorwaerts.csv, bayes_netz_diagnose.csv,
  bayes_netz_kanten.csv, bayes_netz_unabhaengigkeit.csv, bayes_netz_zellen.csv,
  bayes_netz_direkte_effekte.csv, bayes_netz_abm_pruefung.csv, bayes_netz_modulb.csv,
  bayes_netz_kennzahlen.json (Kurzfassung für die Website)

Starten:  .venv/bin/python 10_bayes_netz.py [--schnell]      (keine ABM-Läufe nötig)
Benötigt pgmpy und scikit-learn (requirements.txt).
"""
import hashlib
import json
import logging
import sys
import time
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
import pandas as pd
from scipy.stats import chi2
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore")
logging.getLogger("pgmpy").setLevel(logging.ERROR)
from pgmpy.base import DAG
from pgmpy.causal_discovery import ExpertKnowledge
from pgmpy.estimators import HillClimbSearch
from pgmpy.inference import VariableElimination
from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.parameter_estimator import DiscreteBayesianEstimator

START = time.time()
SCHNELL = "--schnell" in sys.argv
ORDNER = Path(__file__).resolve().parent
ERG = ORDNER / "ergebnisse"
VAL = ORDNER / "validierung"
ERG.mkdir(exist_ok=True)
ENDUNG = "_rauchtest" if SCHNELL else ""
HINWEIS = ("Simulierte Daten (Modell V2, synthetische Bevölkerung Sankt Augustin) · CPTs aus "
           "Design A gelernt · erkundend, nicht präregistriert · von ERIMap inspiriert"
           + (" · RAUCHTEST" if SCHNELL else ""))

# Einstellungen der Statistik (Begründungen im Kopf)
MAX_ELTERN = 4
ESS = 5
ESS_PRUEFEN = (1, 5, 10)
KANTEN_BOOTSTRAP = 10 if SCHNELL else 50        # Struktursuche, Endnetz
KANTEN_BOOTSTRAP_FALTE = 4 if SCHNELL else 15    # ... je Falte
KANTEN_SCHWELLE = 0.7
FALTEN = 5
GUETE_BOOTSTRAP = 200 if SCHNELL else 1000       # Zellen-Bootstrap der Gütemaße
PARAM_BOOTSTRAP = 10 if SCHNELL else 100         # geschichteter Bootstrap der Tabellen
SEEDS = 10 if SCHNELL else 30                    # Rauchtest: nur Seeds 0–9
STUFEN3 = ["gering", "mittel", "hoch"]
NJ = ["nein", "ja"]


# =====================================================================================
# Netz-Definition (damit Teil A und Teil B dieselben Funktionen benutzen)
# =====================================================================================
class Netzdef:
    """Alles, was ein Netz beschreibt: Zustände, Pfeile von Hand (Pflicht/Vorschlag),
    Schichten, welche Rohspalte zu welchem Knoten gehört."""

    def __init__(self, name, ursachen, zustaende, roh_spalte, kanten, pflicht, schichten):
        self.name, self.ursachen, self.zustaende = name, ursachen, zustaende
        self.roh_spalte = roh_spalte              # Knoten -> Rohspalte (Terzile)
        self.kanten, self.pflicht, self.schichten = kanten, pflicht, schichten
        self.vorschlag = [k for k in kanten if k not in pflicht]
        self.kandidaten = [(a, b) for i, sa in enumerate(schichten) for sb in schichten[i + 1:]
                           for a in sa for b in sb if (a, b) not in kanten]


# ---- Teil A: Design A ---------------------------------------------------------------
FAKTOR_KNOTEN = {"K": "Kaelte", "W": "Warnung_spaet", "H": "Herde", "N": "Hilfe_schwach",
                 "M": "Mobilfunk_weit", "A": "Wasserausfall", "S": "Winterkopplung"}
URS_A = list(FAKTOR_KNOTEN.values())
LAGE_A = ["Warnung_erreicht", "Schlangen", "Abreise", "Rettungsdienst"]
K_LUECKE, K_Y1, K_Y2, K_Y2G1 = "Versorgungsluecke", "Y1_Stadt", "Y2_Stadt", "Y2_G1"
ZUST_A = {"Kaelte": ["keine", "B1", "streng"], **{k: NJ for k in URS_A[1:]},
          **{k: STUFEN3 for k in LAGE_A + [K_LUECKE, K_Y1, K_Y2, K_Y2G1]}}
ROH_A = {"Warnung_erreicht": "gewarnt_24h", "Schlangen": "wartestunden_ueberlastet_je_ew",
         "Abreise": "abgereist_72h", "Rettungsdienst": "rd_einsaetze",
         K_LUECKE: "anteil_luecke_lang", K_Y1: "Y1", K_Y2: "Y2", K_Y2G1: "Y2_G1"}
KANTEN_A = [
    ("Mobilfunk_weit", "Warnung_erreicht"),    # P: App/Cell Broadcast brauchen Netz
    ("Warnung_spaet", "Warnung_erreicht"),     # P: Warnzeitpunkt ist eine feste Regel
    ("Herde", "Schlangen"),                    # P: sozial_faktor verstärkt den Nachbar-Hinweisreiz
    ("Warnung_spaet", "Schlangen"),            # V: wer spät gewarnt wird, geht später los
    ("Kaelte", "Schlangen"),                   # V: Kälte -> Wärmestube, Apotheke
    ("Herde", "Abreise"),                      # V: Abreise folgt auch den Nachbarn
    ("Kaelte", "Abreise"),                     # V: abreise_bonus bei Kälte
    ("Mobilfunk_weit", "Rettungsdienst"),      # V: Notruf ohne Netz kommt nicht an
    ("Kaelte", "Rettungsdienst"),              # V: Unterkühlung, Stürze
    ("Winterkopplung", "Rettungsdienst"),      # V: Winter-Kopplungen erzeugen Einsätze
    ("Wasserausfall", K_LUECKE),               # P: ohne Leitungswasser zehrt man vom Vorrat
    ("Hilfe_schwach", K_LUECKE),               # V: Nachbarn teilen Wasser/Essen
    ("Schlangen", K_LUECKE),                   # V: überlastete Läden -> man bekommt nichts
    ("Kaelte", K_Y1),                          # P: Auskühlung ist Teil der Definition von Y1
    ("Winterkopplung", K_Y1),                  # V: Kopplungen kühlen Wohnungen weiter aus
    (K_LUECKE, K_Y1),                          # V: Versorgungsmangel ist zweiter Mangel in Y1
    ("Warnung_erreicht", K_Y1),                # V: "ohne Information" ist ein Mangel in Y1
    ("Kaelte", K_Y2),                          # P: Auskühlung zählt in Y2
    ("Schlangen", K_Y2),                       # V: Warten = Stunden ohne Versorgung
    ("Warnung_erreicht", K_Y2),                # V: Stunden ohne Information zählen in Y2
    (K_LUECKE, K_Y2),                          # V: Versorgungsmangel zählt in Y2
    (K_Y2, K_Y2G1),                            # V: G1 lebt in derselben Lage wie die Stadt
    ("Kaelte", K_Y2G1),                        # V: Ältere kühlen schneller aus
]
PFLICHT_A = [KANTEN_A[i] for i in (0, 1, 2, 10, 13, 17)]
SCHICHTEN_A = [URS_A, LAGE_A, [K_LUECKE], [K_Y1, K_Y2], [K_Y2G1]]
NETZ_A = Netzdef("A", URS_A, ZUST_A, ROH_A, KANTEN_A, PFLICHT_A, SCHICHTEN_A)

# ---- Teil B: Modul B, Block A -------------------------------------------------------
ALPHA_GRENZEN = (0.175, 0.475, 0.775)      # 0–15 % | 20–45 % | 50–75 % | 80–100 %
ZUST_B = {"Vorsorge": ["0-15", "20-45", "50-75", "80-100"], "Last": ["R0", "alle_an"],
          "Verteilung": ["gleich", "geklumpt"],
          **{k: STUFEN3 for k in ["Schlangen", "Hilfe", K_Y2, K_Y2G1]}}
ROH_B = {"Schlangen": "wartestunden_ueberlastet_je_ew", "Hilfe": "netz_hilfe", K_Y2: "Y2",
         K_Y2G1: "Y2_G1"}
KANTEN_B = [("Vorsorge", "Schlangen"),     # P: wer Vorrat hat, steht nicht an
            ("Last", "Schlangen"),         # P: Stressoren der Lage
            ("Vorsorge", "Hilfe"),         # V: Vorsorgende können helfen
            ("Last", "Hilfe"),             # V
            ("Verteilung", "Hilfe"),       # V: geklumpt -> Helfer wohnen anders
            ("Vorsorge", K_Y2),            # P: eigene Vorsorge schützt (Stadt enthält Vorsorgende)
            ("Last", K_Y2),                # P
            ("Schlangen", K_Y2),           # V
            ("Last", K_Y2G1),              # P: Lage trifft auch G1
            ("Schlangen", K_Y2G1),         # V: Herdenschutz über kürzere Schlangen
            ("Hilfe", K_Y2G1),             # V: Herdenschutz über Nachbarschaftshilfe
            ("Verteilung", K_Y2G1)]        # V
# Kein Pfeil Vorsorge -> Y2_G1 von Hand: In Arm 1 behält G1 ihren eigenen Vorsorgestand. Die
# Wirkung auf G1 sollte also nur über Schlangen und Hilfe laufen. Findet die Suche den
# direkten Pfeil trotzdem, gibt es einen Weg, den Schlangen/Hilfe nicht abbilden.
PFLICHT_B = [KANTEN_B[i] for i in (0, 1, 5, 6, 8)]
SCHICHTEN_B = [["Vorsorge", "Last", "Verteilung"], ["Schlangen", "Hilfe"], [K_Y2], [K_Y2G1]]
NETZ_B = Netzdef("B", ["Vorsorge", "Last", "Verteilung"], ZUST_B, ROH_B, KANTEN_B, PFLICHT_B,
                 SCHICHTEN_B)


# =====================================================================================
# Daten laden (versiegelte Läufe, Prüfsumme)
# =====================================================================================
def pruefsumme(datei, siegel):
    """Vergleicht die Datei mit dem Eintrag in der Siegel-Datei (SHA-256)."""
    soll = {z.split()[1].split("/")[-1]: z.split()[0] for z in siegel.read_text().splitlines()
            if z and not z.startswith("#")}
    ist = hashlib.sha256(datei.read_bytes()).hexdigest()
    return soll.get(datei.name) == ist


def lade_gruppen(datei, schluessel):
    gr = pd.read_csv(datei, low_memory=False, usecols=["gruppe", "teil", "Y1", "Y2"] + schluessel)
    gr = gr[gr.teil == "alle"]
    st = gr[gr.gruppe == "stadt"][schluessel + ["Y1", "Y2"]]
    g1 = gr[gr.gruppe == "G1"][schluessel + ["Y1", "Y2"]].rename(columns={"Y1": "Y1_G1", "Y2": "Y2_G1"})
    return st.merge(g1, on=schluessel)


def lade_design_a():
    kz_d, gr_d = VAL / "hauptlauf_v2_kennzahlen.csv.gz", VAL / "hauptlauf_v2_laeufe.csv.gz"
    siegel = VAL / "hauptlauf_v2_versiegelt.sha256"
    ok = pruefsumme(kz_d, siegel) and pruefsumme(gr_d, siegel)
    kz = pd.read_csv(kz_d)
    roh = kz.merge(lade_gruppen(gr_d, ["seed", "zelle"]), on=["seed", "zelle"])
    roh = roh[roh.seed < SEEDS].reset_index(drop=True)
    return roh, ok


def lade_modul_b():
    kz_d, gr_d = VAL / "modulb_hauptlauf_kennzahlen.csv.gz", VAL / "modulb_hauptlauf_laeufe.csv.gz"
    ok = pruefsumme(kz_d, VAL / "modulb_hauptlauf_versiegelt.sha256") and \
        pruefsumme(gr_d, VAL / "modulb_hauptlauf_versiegelt.sha256")
    schl = ["seed", "block", "alpha", "last", "verteilung", "arm", "buendel"]
    kz = pd.read_csv(kz_d)
    kz = kz[kz.block == "A"]
    gr = lade_gruppen(gr_d, schl)
    roh = kz.merge(gr[gr.block == "A"], on=schl).reset_index(drop=True)
    roh = roh[roh.seed.rank(method="dense") <= SEEDS].reset_index(drop=True)
    roh["zelle"] = (roh.alpha.round(2).astype(str) + "_" + roh["last"] + "_" + roh.verteilung)
    return roh, ok


# =====================================================================================
# Diskretisieren
# =====================================================================================
def stufe_von(werte, grenzen, namen):
    return np.array(namen)[np.searchsorted(grenzen, np.asarray(werte, float), side="left")]


def grenzen_bestimmen(nd, L):
    """Terzil-Grenzen NUR aus den Lern-Läufen L."""
    return {k: tuple(np.quantile(L[sp].astype(float), [1 / 3, 2 / 3])) for k, sp in nd.roh_spalte.items()}


def diskretisieren(nd, roh, g):
    d = pd.DataFrame(index=roh.index)
    if nd.name == "A":
        for f, k in FAKTOR_KNOTEN.items():
            d[k] = np.array(ZUST_A[k])[roh[f].to_numpy()]
    else:
        d["Vorsorge"] = stufe_von(roh.alpha, ALPHA_GRENZEN, ZUST_B["Vorsorge"])
        d["Last"] = roh["last"].to_numpy()
        d["Verteilung"] = roh.verteilung.to_numpy()
    for k, sp in nd.roh_spalte.items():
        d[k] = stufe_von(roh[sp], g[k], STUFEN3)
    return d


# =====================================================================================
# Struktur und Tabellen lernen
# =====================================================================================
def lerne_netz(nd, daten, kanten, ess=ESS):
    netz = DiscreteBayesianNetwork(kanten)
    netz.add_nodes_from(nd.zustaende)
    netz.fit(daten[list(nd.zustaende)], estimator=DiscreteBayesianEstimator(
        state_names=nd.zustaende, prior_type="BDeu", equivalent_sample_size=ess))
    return netz


def bic_suche(nd, daten):
    wissen = ExpertKnowledge(required_edges=nd.pflicht, search_space=nd.kanten + nd.kandidaten)
    # Start NUR mit den Pflichtkanten (Vorschläge von Hand stehen im Suchraum und werden wie jede
    # Kante nach dem BIC aufgenommen). Grund (Befund im ersten V2-Lauf): Startet die Suche mit
    # allen Pfeilen von Hand, sind bei Y2_Stadt alle 4 Elternplätze mit schwachen Zwischen-
    # größen belegt; der starke direkte Pfeil Warnung_spaet -> Y2_Stadt (CMI 0,23 nats) kam nicht
    # hinein, weil das Entfernen eines Elternteils allein den BIC erst verschlechtert
    # (lokales Optimum der Hill-Climbing-Suche).
    start = DAG(nd.pflicht)
    start.add_nodes_from(nd.zustaende)
    dag = HillClimbSearch(daten[list(nd.zustaende)]).estimate(
        scoring_method="bic-d", start_dag=start, expert_knowledge=wissen, max_indegree=MAX_ELTERN,
        show_progress=False)
    return [k for k in dag.edges() if k not in nd.pflicht]


def geschichtet(daten, zellen, rng):
    """Bootstrap-Indizes: innerhalb jeder Zelle mit Zurücklegen ziehen."""
    idx = []
    for _, i in pd.Series(np.arange(len(daten))).groupby(np.asarray(zellen)):
        idx.append(rng.choice(i.to_numpy(), len(i)))
    return np.concatenate(idx)


def kanten_bootstrap(nd, daten, zellen, wiederholungen, rng):
    zaehler = dict.fromkeys(nd.vorschlag + nd.kandidaten, 0)
    for _ in range(wiederholungen):
        stp = daten.iloc[geschichtet(daten, zellen, rng)].reset_index(drop=True)
        for k in bic_suche(nd, stp):
            zaehler[k] += 1
    h = pd.Series(zaehler, dtype=float) / wiederholungen
    stabil = h[h >= KANTEN_SCHWELLE].sort_values(ascending=False)
    eltern = {k: sum(1 for a, b in nd.pflicht if b == k) for k in nd.zustaende}
    gewaehlt = []
    for (a, b) in stabil.index:
        if eltern[b] < MAX_ELTERN:
            gewaehlt.append((a, b))
            eltern[b] += 1
    return gewaehlt, h


def g_test(d, x, y, z):
    """Bedingter Unabhängigkeitstest X ⊥ Y | Z (G-Test) mit Effektgröße CMI = G/(2N) in nats."""
    tab = d.groupby(list(z) + [x, y], observed=True).size() if z else d.groupby([x, y]).size()
    G, df = 0.0, 0
    schichten = tab.groupby(level=list(range(len(z)))) if z else [(None, tab)]
    for _, t in schichten:
        m = (t.droplevel(list(range(len(z)))) if z else t).unstack(fill_value=0).to_numpy(float)
        m = m[m.sum(1) > 0][:, m.sum(0) > 0]
        if m.shape[0] < 2 or m.shape[1] < 2:
            continue
        erw = m.sum(1, keepdims=True) * m.sum(0, keepdims=True) / m.sum()
        nz = m > 0
        G += 2 * (m[nz] * np.log(m[nz] / erw[nz])).sum()
        df += (m.shape[0] - 1) * (m.shape[1] - 1)
    return G, df, (chi2.sf(G, df) if df > 0 else np.nan), G / (2 * len(d))


def p_zustand(inf, knoten, zustaende, evidenz, cache):
    """P(knoten ∈ zustaende | evidenz), exakt per Variablen-Elimination (mit Zwischenspeicher)."""
    schl = (id(inf), knoten, tuple(zustaende), tuple(sorted(evidenz.items())))
    if schl not in cache:
        if knoten in evidenz:
            cache[schl] = float(evidenz[knoten] in zustaende)
        else:
            e = inf.query([knoten], evidence=evidenz, show_progress=False)
            cache[schl] = float(sum(e.values[e.state_names[knoten].index(z)] for z in zustaende))
    return cache[schl]


# =====================================================================================
# Gütemaße
# =====================================================================================
EPS = 1e-6


def brier(p, y):
    return float(np.mean((np.asarray(p) - np.asarray(y, float)) ** 2))


def bss(p, y, pg):
    return 1 - brier(p, y) / max(brier(pg, y), 1e-12)


def log_score(p, y):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return float(-np.mean(np.where(np.asarray(y, bool), np.log(p), np.log(1 - p))))


def auc(p, y):
    p, y = np.asarray(p), np.asarray(y, bool)
    if y.all() or (~y).all():
        return np.nan
    r = pd.Series(p).rank().to_numpy()
    return (r[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum())


def kal_steigung(p, y):
    """Logistische Nachkalibrierung logit P(y) = a + b·logit(p); b ≈ 1 ideal."""
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    y = np.asarray(y, float)
    if y.min() == y.max() or np.ptp(p) < 1e-9:
        return np.nan
    try:
        return float(sm.GLM(y, sm.add_constant(np.log(p / (1 - p))),
                            family=sm.families.Binomial()).fit().params[1])
    except Exception:
        return np.nan


def intervall(w):
    w = np.asarray(w, float)
    w = w[np.isfinite(w)]
    return (np.quantile(w, 0.05), np.quantile(w, 0.95)) if len(w) else (np.nan, np.nan)


def wilson(k, n, z=1.645):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    m = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    h = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return m - h, m + h


def zellen_bootstrap_idx(zellen, rng, n):
    """Bootstrap über Zellen (Cluster): ganze Zellen mit Zurücklegen ziehen."""
    gruppen = pd.Series(np.arange(len(zellen))).groupby(np.asarray(zellen)).apply(lambda s: s.to_numpy())
    g = list(gruppen)
    return [np.concatenate([g[j] for j in rng.integers(0, len(g), len(g))]) for _ in range(n)]


def guete(P, y, zellen, rng, n_boot, bezug="grundrate"):
    """Gütemaße je Modell mit Zellen-Bootstrap (gepaart über die Modelle)."""
    idx = zellen_bootstrap_idx(zellen, rng, n_boot)
    zeilen = []
    for m, p in P.items():
        b = [bss(p[i], y[i], P[bezug][i]) for i in idx]
        bl = [log_score(p[i], y[i]) for i in idx]
        zeilen.append({"modell": m, "n": len(y), "brier": brier(p, y), "bss": bss(p, y, P[bezug]),
                       "bss_lo90": intervall(b)[0], "bss_hi90": intervall(b)[1],
                       "log_score": log_score(p, y), "log_lo90": intervall(bl)[0],
                       "log_hi90": intervall(bl)[1], "auc": auc(p, y), "kal_steigung": kal_steigung(p, y)})
    return pd.DataFrame(zeilen), idx


# =====================================================================================
# Teil A: Vorhersagen einer Falte
# =====================================================================================
ZIELE_VW = {"Y1 Stadt hoch": (K_Y1, ["hoch"]), "Y2 Stadt hoch": (K_Y2, ["hoch"]),
            "Y2 G1 hoch": (K_Y2G1, ["hoch"])}
ZIEL_DIAG = {"Kaelte": (["B1", "streng"], "Kältewelle (B1 oder streng)"),
             "Warnung_spaet": (["ja"], "Warnung spät (12 h)"), "Herde": (["ja"], "Herde verstärkt"),
             "Hilfe_schwach": (["ja"], "Nachbarschaftshilfe schwach"),
             "Mobilfunk_weit": (["ja"], "Mobilfunk großflächig aus"),
             "Wasserausfall": (["ja"], "Wasserausfall"), "Winterkopplung": (["ja"], "Winter-Kopplungen")}
BEOB = {"lage": LAGE_A, "lage_folgen": LAGE_A + [K_LUECKE, K_Y1, K_Y2]}


def logit_vorhersage(lern, test, spalten, ziel_ja):
    """Additive logistische Regression (Haupteffekte, L2, C = 1) auf Dummy-Kodierung."""
    X_l = pd.get_dummies(lern[spalten].astype(str), drop_first=False)
    X_t = pd.get_dummies(test[spalten].astype(str), drop_first=False).reindex(columns=X_l.columns,
                                                                               fill_value=0)
    if ziel_ja.min() == ziel_ja.max():
        return np.full(len(test), float(ziel_ja.mean()))
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X_l.to_numpy(float), ziel_ja)
    return m.predict_proba(X_t.to_numpy(float))[:, 1]


def tabelle_vorhersage(lern, test, spalten, knoten, zust, grund):
    tab = lern.groupby(spalten)[knoten].agg(lambda s: (s.isin(zust).sum() + 1) / (len(s) + 2))
    return np.array([float(tab.get(tuple(r), grund)) for r in test[spalten].itertuples(index=False)])


def falte_auswerten(lern, test, netze, mit_diagnose):
    """Vorwärts je Ziel und Wissensstand (szenario/lage); optional Diagnose."""
    cache = {}
    inf = {m: VariableElimination(n) for m, n in netze.items()}
    vw = []
    for zname, (knoten, zust) in ZIELE_VW.items():
        y = test[knoten].isin(zust).to_numpy()
        grund = float(lern[knoten].isin(zust).mean())
        for wissen, ev_sp in (("szenario", URS_A), ("lage", LAGE_A)):
            ev_rows = [dict(zip(ev_sp, r)) for r in test[ev_sp].itertuples(index=False)]
            P = {m: np.array([p_zustand(i, knoten, zust, e, cache) for e in ev_rows])
                 for m, i in inf.items()}
            P["tabelle"] = tabelle_vorhersage(lern, test, ev_sp, knoten, zust, grund)
            P["logit"] = logit_vorhersage(lern, test, ev_sp, lern[knoten].isin(zust).to_numpy())
            P["grundrate"] = np.full(len(test), grund)
            vw.append(pd.DataFrame({"ziel": zname, "wissen": wissen, "lauf_id": test.index,
                                    "eingetreten": y, **{f"p_{m}": p for m, p in P.items()}}))
    rw = []
    if mit_diagnose:
        for variante, beob in BEOB.items():
            ev_rows = [dict(zip(beob, r)) for r in test[beob].itertuples(index=False)]
            for k, (zust, _) in ZIEL_DIAG.items():
                p = np.array([p_zustand(inf["netz"], k, zust, e, cache) for e in ev_rows])
                rw.append(pd.DataFrame({"variante": variante, "ursache": k, "lauf_id": test.index,
                                        "eingetreten": test[k].isin(zust).to_numpy(), "p_netz": p,
                                        "p_prior": float(lern[k].isin(zust).mean())}))
    return pd.concat(vw, ignore_index=True), (pd.concat(rw, ignore_index=True) if rw else None)


# Benannte Szenarien (Design-A-Zellen) für die Vorwärts-Tabelle
def zelle(**f):
    st = {k: 0 for k in FAKTOR_KNOTEN}
    st.update(f)
    return st


SZENARIEN_A = {"R0 (V2-Basis)": zelle(), "K1 Kältewelle (wie B1)": zelle(K=1),
               "K2 strenger Winter": zelle(K=2), "W späte Warnung (wie B2)": zelle(W=1),
               "H Herde verstärkt (wie B3)": zelle(H=1), "A Wasserausfall": zelle(A=1),
               "M Mobilfunk großflächig": zelle(M=1), "N Hilfe schwach": zelle(N=1),
               "K1 + W + H (wie C2)": zelle(K=1, W=1, H=1),
               "alle an (K1)": zelle(K=1, W=1, H=1, N=1, M=1, A=1, S=1)}
VW_SPALTEN = {"P_Y1_hoch": (K_Y1, ["hoch"]), "P_Y2_hoch": (K_Y2, ["hoch"]),
              "P_Y2_G1_hoch": (K_Y2G1, ["hoch"]), "P_Luecke_hoch": (K_LUECKE, ["hoch"])}
FAELLE = {"nichts beobachtet\n(Prior)": {}, "wenige gewarnt": {"Warnung_erreicht": "gering"},
          "lange Schlangen": {"Schlangen": "hoch"}, "viele Abreisen": {"Abreise": "hoch"},
          "Rettungsdienst\nstark gefordert": {"Rettungsdienst": "hoch"},
          "ruhige Lage\n(Schlangen gering,\nviele gewarnt)": {"Schlangen": "gering", "Warnung_erreicht": "hoch"},
          "Versorgungslücke hoch": {K_LUECKE: "hoch"}, "Y1 hoch\n(Mehrfachmangel)": {K_Y1: "hoch"}}


def abfragen_a(netz):
    cache = {}
    inf = VariableElimination(netz)
    vw = {}
    for n, st in SZENARIEN_A.items():
        ev = {FAKTOR_KNOTEN[f]: ZUST_A[FAKTOR_KNOTEN[f]][v] for f, v in st.items()}
        for sp, (k, z) in VW_SPALTEN.items():
            vw[(n, sp)] = p_zustand(inf, k, z, ev, cache)
    dg = {(n, k): (np.nan if k in ev else p_zustand(inf, k, z, ev, cache))
          for n, ev in FAELLE.items() for k, (z, _) in ZIEL_DIAG.items()}
    return vw, dg


# =====================================================================================
# Hauptprogramm Teil A
# =====================================================================================
def teil_a():
    nd = NETZ_A
    roh, siegel_ok = lade_design_a()
    print(f"A) Design A: {len(roh)} Läufe, {roh.zelle.nunique()} Zellen; Siegel geprüft: "
          f"{'ja, Daten unverändert' if siegel_ok else 'NEIN – Daten weichen vom Siegel ab!'}")
    zellen = roh.zelle.to_numpy()
    ergebnis = {"siegel_ok": bool(siegel_ok), "laeufe": int(len(roh)), "zellen": int(roh.zelle.nunique())}

    # Direkte Effekte im ABM (balancierter Plan: Effekt = Mittel "an" − Mittel "aus",
    # gemittelt über alle anderen Faktoren); Intervall aus Zellen-Bootstrap
    effekte = []
    brng = np.random.default_rng(12)
    zell_mittel = roh.groupby("zelle").agg({**{f: "first" for f in FAKTOR_KNOTEN},
                                            **{sp: "mean" for sp in ROH_A.values()}})
    for f, k in FAKTOR_KNOTEN.items():
        for stufe_an in ([1, 2] if f == "K" else [1]):
            for sp in ["Y1", "Y2", "Y2_G1", "anteil_luecke_lang", "wartestunden_ueberlastet_je_ew",
                       "gewarnt_24h"]:
                x = zell_mittel.loc[zell_mittel[f] == stufe_an, sp].to_numpy()
                y0 = zell_mittel.loc[zell_mittel[f] == 0, sp].to_numpy()
                b = [brng.choice(x, len(x)).mean() - brng.choice(y0, len(y0)).mean() for _ in range(500)]
                effekte.append({"faktor": f, "knoten": k, "stufe": ZUST_A[k][stufe_an], "groesse": sp,
                                "mittel_aus": y0.mean(), "mittel_an": x.mean(), "effekt_abm": x.mean() - y0.mean(),
                                "lo90": intervall(b)[0], "hi90": intervall(b)[1]})

    # ---------------------------------------------------------------------------------
    # Kreuzvalidierung nach Seeds und nach Zellen
    # ---------------------------------------------------------------------------------
    rng = np.random.default_rng(13)
    seeds = np.sort(roh.seed.unique())
    falte_seed = dict(zip(seeds, rng.permutation(np.arange(len(seeds)) % FALTEN)))
    zl = np.sort(roh.zelle.unique())
    falte_zelle = dict(zip(zl, rng.permutation(np.arange(len(zl)) % FALTEN)))
    cv = {"seeds": roh.seed.map(falte_seed).to_numpy(), "zellen": roh.zelle.map(falte_zelle).to_numpy()}
    vw_alle, rw_alle, kanten_falten = [], [], []
    for art, falte in cv.items():
        print(f"B) {FALTEN}-fache Kreuzvalidierung nach {art} (Grenzen, Struktur-Bootstrap mit "
              f"{KANTEN_BOOTSTRAP_FALTE} Wiederholungen und Tabellen je Falte neu) ...")
        for f in range(FALTEN):
            L, T = roh[falte != f], roh[falte == f]
            g = grenzen_bestimmen(nd, L)
            lern, test = diskretisieren(nd, L, g), diskretisieren(nd, T, g)
            stabil, _ = kanten_bootstrap(nd, lern, L.zelle.to_numpy(), KANTEN_BOOTSTRAP_FALTE,
                                         np.random.default_rng(100 + f))
            kanten_falten.append(stabil)
            netze = {"netz": lerne_netz(nd, lern, nd.pflicht + stabil), "hand": lerne_netz(nd, lern, nd.kanten)}
            if art == "seeds":
                for e in ESS_PRUEFEN:
                    if e != ESS:
                        netze[f"ess{e}"] = lerne_netz(nd, lern, nd.pflicht + stabil, ess=e)
            vw, rw = falte_auswerten(lern, test, netze, mit_diagnose=(art == "seeds"))
            vw["cv"], vw["falte"] = art, f
            vw_alle.append(vw)
            if rw is not None:
                rw["falte"] = f
                rw_alle.append(rw)
            print(f"   Falte {f + 1}: {sum(k not in nd.kanten for k in stabil)} neue Kanten, "
                  f"{sum(k not in stabil for k in nd.vorschlag)} Vorschläge entfernt "
                  f"({time.time() - START:.0f} s)", flush=True)
    vw = pd.concat(vw_alle, ignore_index=True)
    rw = pd.concat(rw_alle, ignore_index=True)
    vw["zelle"] = zellen[vw.lauf_id]
    rw["zelle"] = zellen[rw.lauf_id]

    kal = []
    grb = np.random.default_rng(14)
    namen_m = {"netz": f"Netz ergänzt (ESS {ESS})", "hand": "Netz von Hand", "tabelle": "Tabelle direkt",
               "logit": "logistische Regression", "grundrate": "Grundrate",
               **{f"ess{e}": f"Netz ergänzt (ESS {e})" for e in ESS_PRUEFEN}}
    for (art, wissen, ziel), gr in vw.groupby(["cv", "wissen", "ziel"], sort=False):
        modelle = [c[2:] for c in gr.columns if c.startswith("p_") and gr[c].notna().all()]
        P = {m: gr[f"p_{m}"].to_numpy() for m in modelle}
        y = gr.eingetreten.to_numpy()
        tab, idx = guete(P, y, gr.zelle.to_numpy(), grb, GUETE_BOOTSTRAP)
        tab.insert(0, "teil", f"vorwaerts_{art}_{wissen}")
        tab.insert(1, "was", ziel)
        tab["modell_text"] = tab.modell.map(namen_m)
        kal.append(tab)
        d = [bss(P["netz"][i], y[i], P["grundrate"][i]) - bss(P["tabelle"][i], y[i], P["grundrate"][i]) for i in idx]
        dl = [bss(P["netz"][i], y[i], P["grundrate"][i]) - bss(P["logit"][i], y[i], P["grundrate"][i]) for i in idx]
        kal.append(pd.DataFrame([
            {"teil": f"vergleich_{art}_{wissen}", "was": ziel, "modell": "netz−tabelle",
             "bss": bss(P["netz"], y, P["grundrate"]) - bss(P["tabelle"], y, P["grundrate"]),
             "bss_lo90": intervall(d)[0], "bss_hi90": intervall(d)[1]},
            {"teil": f"vergleich_{art}_{wissen}", "was": ziel, "modell": "netz−logit",
             "bss": bss(P["netz"], y, P["grundrate"]) - bss(P["logit"], y, P["grundrate"]),
             "bss_lo90": intervall(dl)[0], "bss_hi90": intervall(dl)[1]}]))
    for (variante, k), gr in rw.groupby(["variante", "ursache"], sort=False):
        P = {"netz": gr.p_netz.to_numpy(), "prior": gr.p_prior.to_numpy()}
        tab, _ = guete(P, gr.eingetreten.to_numpy(), gr.zelle.to_numpy(), grb, GUETE_BOOTSTRAP // 2,
                       bezug="prior")
        tab = tab[tab.modell == "netz"]
        tab.insert(0, "teil", f"diagnose_{variante}")
        tab.insert(1, "was", ZIEL_DIAG[k][1])
        tab["kurz"] = k
        kal.append(tab)
    kal = pd.concat(kal, ignore_index=True)
    kal.to_csv(ERG / f"bayes_netz_kalibrierung{ENDUNG}.csv", index=False, float_format="%.4f")
    zeige = kal[kal.modell.isin(["netz", "hand", "tabelle", "logit", "netz−tabelle", "netz−logit"])]
    print(zeige[["teil", "was", "modell", "bss", "bss_lo90", "bss_hi90", "auc", "kal_steigung"]]
          .round(3).to_string(index=False))

    # ---------------------------------------------------------------------------------
    # Endnetz aus allen Läufen
    # ---------------------------------------------------------------------------------
    print(f"C) Endnetz: Struktur-Bootstrap mit {KANTEN_BOOTSTRAP} Wiederholungen ...", flush=True)
    g = grenzen_bestimmen(nd, roh)
    daten = diskretisieren(nd, roh, g)
    ergebnis["grenzen"] = {k: [round(float(v), 4) for v in w] for k, w in g.items()}
    print("   Terzil-Grenzen: " + "; ".join(f"{k} {w[0]:.3g}/{w[1]:.3g}" for k, w in g.items()))
    stabil, haeuf = kanten_bootstrap(nd, daten, zellen, KANTEN_BOOTSTRAP, np.random.default_rng(20))
    alle_k = nd.pflicht + nd.vorschlag + nd.kandidaten
    kanten_tab = pd.DataFrame({
        "von": [a for a, b in alle_k], "nach": [b for a, b in alle_k],
        "art": ["Pflicht (von Hand)"] * len(nd.pflicht) + ["Vorschlag (von Hand)"] * len(nd.vorschlag)
        + ["neu (Kandidat)"] * len(nd.kandidaten),
        "bootstrap_haeufigkeit": [1.0 if k in nd.pflicht else haeuf[k] for k in alle_k],
        "in_falten_gewaehlt": [2 * FALTEN if k in nd.pflicht else sum(k in kf for kf in kanten_falten)
                               for k in alle_k],
        "im_endnetz": [k in nd.pflicht or k in stabil for k in alle_k]}).sort_values(
        "bootstrap_haeufigkeit", ascending=False)
    kanten_tab.to_csv(ERG / f"bayes_netz_kanten{ENDUNG}.csv", index=False, float_format="%.3f")
    neu = [k for k in stabil if k not in nd.kanten]
    entfernt = [k for k in nd.vorschlag if k not in stabil]
    print("   neue Kanten: " + ("; ".join(f"{a} -> {b} ({haeuf[(a, b)]:.0%})" for a, b in neu) or "keine"))
    print("   entfernte Vorschläge: " + ("; ".join(f"{a} -> {b} ({haeuf[(a, b)]:.0%})" for a, b in entfernt)
                                         or "keine"))
    netz = lerne_netz(nd, daten, nd.pflicht + stabil)
    assert netz.check_model()
    ergebnis["kanten_neu"] = [f"{a} -> {b}" for a, b in neu]
    ergebnis["kanten_entfernt"] = [f"{a} -> {b}" for a, b in entfernt]

    # G-Tests
    tests = []
    eltern = {k: list(netz.get_parents(k)) for k in nd.zustaende}
    for a, b in netz.edges():
        G, df, p, cmi = g_test(daten, a, b, [e for e in eltern[b] if e != a])
        tests.append({"art": "Kante im Netz", "von": a, "nach": b, "G": G, "df": df, "p": p, "cmi_nats": cmi})
    for a, b in nd.vorschlag + nd.kandidaten:
        if (a, b) not in stabil:
            G, df, p, cmi = g_test(daten, a, b, eltern[b])
            tests.append({"art": "fehlende Kante", "von": a, "nach": b, "G": G, "df": df, "p": p,
                          "cmi_nats": cmi})
    tests = pd.DataFrame(tests)
    for art, gr in tests.groupby("art"):
        o = gr.p.fillna(1).sort_values().index
        holm = np.maximum.accumulate([(len(o) - i) * tests.loc[j, "p"] for i, j in enumerate(o)])
        tests.loc[o, "p_holm"] = np.minimum(holm, 1)
    tests.to_csv(ERG / f"bayes_netz_unabhaengigkeit{ENDUNG}.csv", index=False, float_format="%.4g")
    fehlend = tests[(tests.art == "fehlende Kante") & (tests.p_holm < 0.01) & (tests.cmi_nats >= 0.005)]
    schwach = tests[(tests.art == "Kante im Netz") & (tests.cmi_nats < 0.005)]
    print(f"   G-Tests: {len(schwach)} Kanten mit kaum Wirkung (CMI < 0,005); {len(fehlend)} fehlende "
          f"Kanten mit deutlicher Abhängigkeit (Holm p < 0,01, CMI ≥ 0,005)")
    if len(fehlend):
        print(fehlend.sort_values("cmi_nats", ascending=False).head(8)[["von", "nach", "cmi_nats", "p_holm"]]
              .round(4).to_string(index=False))
    ergebnis["gtest_fehlende_kanten_deutlich"] = int(len(fehlend))

    zz = []
    for k in nd.zustaende:
        el = eltern[k]
        if not el:
            continue
        n_je = daten.groupby(el).size()
        voll = n_je.reindex(pd.MultiIndex.from_product([ZUST_A[e] for e in el]) if len(el) > 1
                            else ZUST_A[el[0]], fill_value=0)
        zz.append({"knoten": k, "eltern": ", ".join(el), "zeilen": len(voll), "leer": int((voll == 0).sum()),
                   "unter_5": int((voll < 5).sum()), "median_faelle": float(voll.median())})
    pd.DataFrame(zz).to_csv(ERG / f"bayes_netz_zellen{ENDUNG}.csv", index=False)

    # Abfragen mit geschichtetem Parameter-Bootstrap
    print(f"D) Abfragen mit Parameter-Bootstrap ({PARAM_BOOTSTRAP} Wiederholungen) ...", flush=True)
    vw_p, dg_p = abfragen_a(netz)
    prng = np.random.default_rng(21)
    vw_b, dg_b = [], []
    for _ in range(PARAM_BOOTSTRAP):
        nb = lerne_netz(nd, daten.iloc[geschichtet(daten, zellen, prng)].reset_index(drop=True),
                        nd.pflicht + stabil)
        a, b = abfragen_a(nb)
        vw_b.append(a)
        dg_b.append(b)
    vorwaerts = []
    for name, st in SZENARIEN_A.items():
        zname = "".join(f"{k}{v}" for k, v in st.items())
        z = {"szenario": name, "zelle": zname}
        teil = daten[roh.zelle.to_numpy() == zname]
        for sp, (k, w) in VW_SPALTEN.items():
            lo, hi = intervall([b[(name, sp)] for b in vw_b])
            z[sp], z[f"{sp}_lo90"], z[f"{sp}_hi90"] = vw_p[(name, sp)], lo, hi
            z[f"{sp}_abm"] = float(teil[k].isin(w).mean()) if len(teil) else np.nan
        vorwaerts.append(z)
    vorwaerts = pd.DataFrame(vorwaerts)
    vorwaerts.to_csv(ERG / f"bayes_netz_vorwaerts{ENDUNG}.csv", index=False, float_format="%.3f")
    print(vorwaerts[["szenario"] + list(VW_SPALTEN)].round(2).to_string(index=False))
    diagnose = []
    for name in FAELLE:
        z = {"beobachtung": name.replace("\n", " ")}
        for k in ZIEL_DIAG:
            lo, hi = intervall([b[(name, k)] for b in dg_b])
            z[f"P_{k}"], z[f"P_{k}_lo90"], z[f"P_{k}_hi90"] = dg_p[(name, k)], lo, hi
        diagnose.append(z)
    diagnose = pd.DataFrame(diagnose)
    diagnose.to_csv(ERG / f"bayes_netz_diagnose{ENDUNG}.csv", index=False, float_format="%.3f")

    # ABM-Prüfung je Zelle: Vorhersage aus der Zellen-Kreuzvalidierung (Zelle nicht gelernt)
    # gegen den Anteil in den Läufen dieser Zelle
    pr = []
    v = vw[(vw.cv == "zellen") & (vw.wissen == "szenario")]
    for (ziel, zname), gr in v.groupby(["ziel", "zelle"]):
        k = int(gr.eingetreten.sum())
        lo, hi = wilson(k, len(gr))
        pr.append({"ziel": ziel, "zelle": zname, "netz_ohne_zelle": gr.p_netz.mean(),
                   "logit_ohne_zelle": gr.p_logit.mean(), "abm_anteil": k / len(gr),
                   "abm_lo90": lo, "abm_hi90": hi, "laeufe": len(gr)})
    pr = pd.DataFrame(pr)
    pr["netz_im_intervall"] = (pr.netz_ohne_zelle >= pr.abm_lo90) & (pr.netz_ohne_zelle <= pr.abm_hi90)
    pr.to_csv(ERG / f"bayes_netz_abm_pruefung{ENDUNG}.csv", index=False, float_format="%.3f")
    abm_kz = pr.groupby("ziel").apply(lambda d: pd.Series({
        "im_intervall": int(d.netz_im_intervall.sum()), "zellen": len(d),
        "mae_netz": float(np.mean(np.abs(d.netz_ohne_zelle - d.abm_anteil))),
        "mae_logit": float(np.mean(np.abs(d.logit_ohne_zelle - d.abm_anteil)))}))
    print("   ABM-Prüfung je Zelle (Zelle beim Lernen ausgelassen):")
    print(abm_kz.round(3).to_string())

    # Effekte im Netz (ΔP(hoch)) neben die direkten Effekte im ABM
    inf, cache = VariableElimination(netz), {}
    effekte = pd.DataFrame(effekte)
    ziel_knoten = {"Y1": K_Y1, "Y2": K_Y2, "Y2_G1": K_Y2G1, "anteil_luecke_lang": K_LUECKE,
                   "wartestunden_ueberlastet_je_ew": "Schlangen", "gewarnt_24h": "Warnung_erreicht"}
    effekte["delta_p_hoch_netz"] = [
        p_zustand(inf, ziel_knoten[r.groesse], ["hoch"], {r.knoten: r.stufe}, cache)
        - p_zustand(inf, ziel_knoten[r.groesse], ["hoch"], {r.knoten: ZUST_A[r.knoten][0]}, cache)
        for r in effekte.itertuples()]
    effekte.to_csv(ERG / f"bayes_netz_direkte_effekte{ENDUNG}.csv", index=False, float_format="%.4f")

    # Kurzfassung
    def hole(teil, was, modell):
        z = kal[(kal.teil == teil) & (kal.was == was) & (kal.modell == modell)].iloc[0]
        return [round(float(z.bss), 3), round(float(z.bss_lo90), 3), round(float(z.bss_hi90), 3)]
    ergebnis["vorwaerts"] = {f"{art}/{wissen}/{ziel}": {m: hole(f"vorwaerts_{art}_{wissen}", ziel, m)
                                                         for m in ["netz", "hand", "tabelle", "logit"]}
                             for art in cv for wissen in ("szenario", "lage") for ziel in ZIELE_VW}
    ergebnis["kalibrierungssteigung_netz_zellen_szenario"] = {
        ziel: round(float(kal[(kal.teil == "vorwaerts_zellen_szenario") & (kal.was == ziel)
                              & (kal.modell == "netz")].kal_steigung.iloc[0]), 2) for ziel in ZIELE_VW}
    ergebnis["diagnose_bss"] = {v_: {ZIEL_DIAG[k][1]: hole(f"diagnose_{v_}", ZIEL_DIAG[k][1], "netz")
                                     for k in ZIEL_DIAG} for v_ in BEOB}
    ergebnis["abm_pruefung"] = {z: {k: (int(v) if k in ("im_intervall", "zellen") else round(float(v), 3))
                                    for k, v in r.items()} for z, r in abm_kz.iterrows()}

    zeichne_struktur(netz, neu, entfernt, haeuf)
    zeichne_inferenz(vorwaerts, diagnose)
    zeichne_kalibrierung(vw, kal, pr)
    return ergebnis


# =====================================================================================
# Teil B: Modul B (Herdenschutz durch Vorsorge)
# =====================================================================================
def teil_b():
    nd = NETZ_B
    roh, siegel_ok = lade_modul_b()
    print(f"E) Modul B, Block A: {len(roh)} Läufe, {roh.zelle.nunique()} Zellen; Siegel geprüft: "
          f"{'ja' if siegel_ok else 'NEIN'}")
    zellen = roh.zelle.to_numpy()
    falte = roh.seed.map(dict(zip(np.sort(roh.seed.unique()),
                                  np.random.default_rng(31).permutation(np.arange(roh.seed.nunique()) % FALTEN))))
    vw, kanten_f = [], []
    ev_sp = nd.ursachen
    for f in range(FALTEN):
        L, T = roh[falte != f], roh[falte == f]
        g = grenzen_bestimmen(nd, L)
        lern, test = diskretisieren(nd, L, g), diskretisieren(nd, T, g)
        stabil, _ = kanten_bootstrap(nd, lern, L.zelle.to_numpy(), KANTEN_BOOTSTRAP_FALTE,
                                     np.random.default_rng(300 + f))
        kanten_f.append(stabil)
        inf = {"netz": VariableElimination(lerne_netz(nd, lern, nd.pflicht + stabil)),
               "hand": VariableElimination(lerne_netz(nd, lern, nd.kanten))}
        cache = {}
        y = test[K_Y2G1].eq("hoch").to_numpy()
        grund = float(lern[K_Y2G1].eq("hoch").mean())
        evs = [dict(zip(ev_sp, r)) for r in test[ev_sp].itertuples(index=False)]
        P = {m: np.array([p_zustand(i, K_Y2G1, ["hoch"], e, cache) for e in evs]) for m, i in inf.items()}
        P["tabelle"] = tabelle_vorhersage(lern, test, ev_sp, K_Y2G1, ["hoch"], grund)
        P["grundrate"] = np.full(len(test), grund)
        vw.append(pd.DataFrame({"zelle": zellen[T.index], "eingetreten": y, **{f"p_{m}": p for m, p in P.items()}}))
    vw = pd.concat(vw, ignore_index=True)
    P = {m[2:]: vw[m].to_numpy() for m in vw.columns if m.startswith("p_")}
    kal_b, _ = guete(P, vw.eingetreten.to_numpy(), vw.zelle.to_numpy(), np.random.default_rng(32),
                     GUETE_BOOTSTRAP)
    print(kal_b[["modell", "bss", "bss_lo90", "bss_hi90", "auc", "kal_steigung"]].round(3).to_string(index=False))

    g = grenzen_bestimmen(nd, roh)
    daten = diskretisieren(nd, roh, g)
    stabil, haeuf = kanten_bootstrap(nd, daten, zellen, KANTEN_BOOTSTRAP, np.random.default_rng(33))
    neu = [k for k in stabil if k not in nd.kanten]
    entfernt = [k for k in nd.vorschlag if k not in stabil]
    print("   neue Kanten: " + ("; ".join(f"{a} -> {b} ({haeuf[(a, b)]:.0%})" for a, b in neu) or "keine"))
    print("   entfernte Vorschläge: " + ("; ".join(f"{a} -> {b} ({haeuf[(a, b)]:.0%})" for a, b in entfernt)
                                         or "keine"))
    netz = lerne_netz(nd, daten, nd.pflicht + stabil)

    # Vorwärts: P(Y2_G1 hoch | Vorsorge, Last), über Verteilung gemittelt; Diagnose:
    # P(Vorsorge ≥ 50 % | Schlangen, Hilfe)
    def abfrage(n_):
        inf_, c_ = VariableElimination(n_), {}
        a = {(v, l): p_zustand(inf_, K_Y2G1, ["hoch"], {"Vorsorge": v, "Last": l}, c_)
             for v in ZUST_B["Vorsorge"] for l in ZUST_B["Last"]}
        d = {(s, l): p_zustand(inf_, "Vorsorge", ["50-75", "80-100"], {"Schlangen": s, "Last": l}, c_)
             for s in STUFEN3 for l in ZUST_B["Last"]}
        return a, d
    a0, d0 = abfrage(netz)
    rng = np.random.default_rng(34)
    bo = [abfrage(lerne_netz(nd, daten.iloc[geschichtet(daten, zellen, rng)].reset_index(drop=True),
                             nd.pflicht + stabil)) for _ in range(PARAM_BOOTSTRAP)]
    zeilen = []
    for (v, l), p in a0.items():
        lo, hi = intervall([b[0][(v, l)] for b in bo])
        m = (daten.Vorsorge == v) & (daten.Last == l)
        zeilen.append({"abfrage": "P(Y2_G1 hoch | Vorsorge, Last)", "vorsorge": v, "last": l, "p": p,
                       "lo90": lo, "hi90": hi, "abm_anteil": float(daten.loc[m, K_Y2G1].eq("hoch").mean())})
    for (s, l), p in d0.items():
        lo, hi = intervall([b[1][(s, l)] for b in bo])
        m = (daten.Schlangen == s) & (daten.Last == l)
        zeilen.append({"abfrage": "P(Vorsorge ≥ 50 % | Schlangen, Last)", "schlangen": s, "last": l, "p": p,
                       "lo90": lo, "hi90": hi,
                       "abm_anteil": float(daten.loc[m, "Vorsorge"].isin(["50-75", "80-100"]).mean())})
    tab = pd.DataFrame(zeilen)
    tab.to_csv(ERG / f"bayes_netz_modulb{ENDUNG}.csv", index=False, float_format="%.3f")
    kal_b.insert(0, "teil", "modulb_vorwaerts_seeds")
    kal_b.to_csv(ERG / f"bayes_netz_modulb_guete{ENDUNG}.csv", index=False, float_format="%.4f")
    print(tab.round(3).to_string(index=False))
    zeichne_modulb(netz, tab, kal_b, g, neu, haeuf)
    k = kal_b.set_index("modell")
    return {"laeufe": int(len(roh)), "siegel_ok": bool(siegel_ok),
            "grenze_y2_g1_hoch_h": round(float(g[K_Y2G1][1]), 2),
            "bss_y2_g1_hoch": {m: [round(float(k.loc[m, c]), 3) for c in ("bss", "bss_lo90", "bss_hi90")]
                               for m in ["netz", "hand", "tabelle"]},
            "kanten_neu": [f"{a} -> {b}" for a, b in neu], "kanten_entfernt": [f"{a} -> {b}" for a, b in entfernt],
            "p_y2_g1_hoch": {f"{v}/{l}": round(p, 3) for (v, l), p in a0.items()}}


# =====================================================================================
# Grafiken
# =====================================================================================
SCHICHT_FARBE = ["#cfe2f3", "#d9ead3", "#fff2cc", "#f4cccc", "#d9d2e9"]
SCHICHT_NAME = ["1 Stressoren (Design A)", "2 Lagemeldungen", "3 Versorgung", "4 Folgen Stadt",
                "5 Folgen Randgruppe G1"]
LESBAR = {"Kaelte": "Kälte\nkeine / B1 / streng", "Warnung_spaet": "Warnung spät\n(12 h)",
          "Herde": "Herdenverhalten\nverstärkt", "Hilfe_schwach": "Nachbarschafts-\nhilfe schwach",
          "Mobilfunk_weit": "Mobilfunk\ngroßflächig aus", "Wasserausfall": "Wasserausfall",
          "Winterkopplung": "Winter-\nKopplungen", "Warnung_erreicht": "Lagemeldung:\nAnteil gewarnt (24 h)",
          "Schlangen": "Lagemeldung:\nSchlangen (Wartestd.)", "Abreise": "Lagemeldung:\nAbreise",
          "Rettungsdienst": "Lagemeldung:\nRettungsdienst-Einsätze",
          K_LUECKE: "Versorgungslücke\n(≥ 12 h ohne Essen/Wasser)", K_Y1: "Y1 Stadt\n(Mehrfachmangel ≥ 12 h)",
          K_Y2: "Y2 Stadt\n(Deprivationsstunden)", K_Y2G1: "Y2 Randgruppe G1\n(allein ab 75)"}


def positionen():
    pos = {k: (1.1 + i * 2.05, 6.2) for i, k in enumerate(URS_A)}
    for i, k in enumerate(LAGE_A):
        pos[k] = (1.8 + i * 3.4, 4.6)
    pos[K_LUECKE] = (11.0, 3.1)
    pos[K_Y1], pos[K_Y2] = (3.4, 1.7), (7.6, 1.7)
    pos[K_Y2G1] = (7.6, 0.35)
    return pos


def schicht(k):
    return next(i for i, s in enumerate(SCHICHTEN_A) if k in s)


def zeichne_struktur(netz, neu, entfernt, haeuf):
    pos = positionen()
    fig, ax = plt.subplots(figsize=(15, 9))
    for a, b in entfernt:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        ax.add_patch(FancyArrowPatch((x1, y1 - 0.3), (x2, y2 + 0.3), arrowstyle="-|>", mutation_scale=8,
                                     color="lightgrey", lw=0.8, ls=":", connectionstyle="arc3,rad=0.04"))
    for a, b in netz.edges():
        (x1, y1), (x2, y2) = pos[a], pos[b]
        n = (a, b) in neu
        ax.add_patch(FancyArrowPatch((x1, y1 - 0.3), (x2, y2 + 0.3), arrowstyle="-|>", mutation_scale=11,
                                     color="tab:red" if n else "grey", lw=1.4 if n else 0.9,
                                     alpha=0.9 if n else 0.65, ls="--" if n else "-",
                                     connectionstyle="arc3,rad=0.04"))
        if n:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{haeuf[(a, b)]:.0%}", color="tab:red", fontsize=8,
                    ha="center", bbox=dict(fc="white", ec="none", pad=0.5))
    ax.plot([], [], c="grey", label="von Hand (Mechanismus in abm.py), von den Daten gestützt")
    ax.plot([], [], c="lightgrey", ls=":", label="von Hand vorgeschlagen, von der Strukturprüfung entfernt")
    ax.plot([], [], c="tab:red", ls="--", label=f"ergänzt: in ≥ {KANTEN_SCHWELLE:.0%} von {KANTEN_BOOTSTRAP} "
                                                "Bootstrap-Suchen (BIC)")
    ax.legend(loc="lower right", fontsize=9)
    for k, (x, y) in pos.items():
        ax.add_patch(FancyBboxPatch((x - 0.95, y - 0.32), 1.9, 0.64, boxstyle="round,pad=0.03",
                                    fc=SCHICHT_FARBE[schicht(k)], ec="k", lw=0.8, zorder=3))
        ax.text(x, y, LESBAR[k], ha="center", va="center", fontsize=8.2, zorder=4)
    for i, (n_, f) in enumerate(zip(SCHICHT_NAME, SCHICHT_FARBE)):
        ax.add_patch(FancyBboxPatch((12.4, 2.4 - i * 0.45), 0.3, 0.28, boxstyle="round,pad=0.02", fc=f, ec="k"))
        ax.text(12.8, 2.54 - i * 0.45, n_, va="center", fontsize=9)
    ax.set_xlim(0, 15.4)
    ax.set_ylim(-0.2, 6.8)
    ax.axis("off")
    ax.set_title("Bayes'sches Netz V2: Stressoren → Lagemeldungen → Versorgung → Folgen (Stadt, Randgruppe G1)\n"
                 f"gelernt aus Design A (5.760 Läufe, 56.060 Agenten); höchstens {MAX_ELTERN} Eltern, "
                 f"Dirichlet-Prior ESS = {ESS}", fontsize=11.5)
    fig.text(0.5, 0.01, HINWEIS, ha="center", fontsize=8.5, color="grey")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(ERG / f"bayes_netz_struktur{ENDUNG}.png", dpi=130)
    plt.close(fig)


def zeichne_inferenz(vorwaerts, diagnose):
    fig, axs = plt.subplots(1, 2, figsize=(21, 8.5), gridspec_kw={"width_ratios": [1.0, 1.7]})
    ax = axs[0]
    sp = list(VW_SPALTEN)
    mat = vorwaerts[sp].to_numpy() * 100
    bild = ax.imshow(mat, cmap="Reds", vmin=0, vmax=100, aspect="auto")
    for i in range(mat.shape[0]):
        for j, s in enumerate(sp):
            ax.text(j, i, f"{mat[i, j]:.0f} ({vorwaerts.loc[i, f'{s}_lo90'] * 100:.0f}–"
                          f"{vorwaerts.loc[i, f'{s}_hi90'] * 100:.0f})\nABM {vorwaerts.loc[i, f'{s}_abm'] * 100:.0f}",
                    ha="center", va="center", fontsize=7.3, color="white" if mat[i, j] > 60 else "k")
    ax.set_yticks(range(len(vorwaerts)), vorwaerts.szenario, fontsize=9)
    ax.set_xticks(range(len(sp)), ["Y1 Stadt\nhoch", "Y2 Stadt\nhoch", "Y2 G1\nhoch", "Versorgungs-\nlücke hoch"],
                  fontsize=8.5)
    ax.set_title("Vorwärts: P(Folge hoch | Szenario) in %\n(90-%-Spanne aus Tabellen-Bootstrap; ABM = Anteil "
                 "in den 30 Läufen der Zelle)", fontsize=10)
    fig.colorbar(bild, ax=ax, fraction=0.04, label="%")
    ax = axs[1]
    namen = list(FAELLE)
    farben = ["tab:blue", "tab:orange", "tab:red", "tab:green", "tab:purple", "tab:cyan", "tab:brown"]
    br = 0.8 / len(ZIEL_DIAG)
    for j, (k, (_, text)) in enumerate(ZIEL_DIAG.items()):
        w = diagnose[f"P_{k}"].to_numpy() * 100
        lo, hi = diagnose[f"P_{k}_lo90"].to_numpy() * 100, diagnose[f"P_{k}_hi90"].to_numpy() * 100
        x = np.arange(len(namen)) + (j - (len(ZIEL_DIAG) - 1) / 2) * br
        ax.bar(x, np.nan_to_num(w), br, color=farben[j], label=text)
        ok = ~np.isnan(w)
        ax.errorbar(x[ok], w[ok], yerr=[w[ok] - lo[ok], hi[ok] - w[ok]], fmt="none", ecolor="k", lw=0.6, capsize=1.2)
        for xi, wi, hii in zip(x, w, hi):
            ax.text(xi, (0 if np.isnan(wi) else hii) + 1.2, "bek." if np.isnan(wi) else f"{wi:.0f}",
                    ha="center", fontsize=5.8)
    ax.set_xticks(range(len(namen)), namen, fontsize=8)
    ax.set_ylim(0, 118)
    ax.set_ylabel("P(Stressor liegt vor | Beobachtung) in %")
    ax.set_title("Rückwärts (Diagnose): Welche Stressoren liegen wahrscheinlich vor?\n"
                 "Prior = Versuchsplan (50 %, Kälte 67 %); Striche = 90-%-Spanne", fontsize=10)
    ax.legend(fontsize=8, loc="upper center", ncol=4)
    fig.suptitle("Bayes'sches Netz V2: Schlüsse in beide Richtungen", fontsize=13)
    fig.text(0.5, 0.01, HINWEIS, ha="center", fontsize=8.5, color="grey")
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(ERG / f"bayes_netz_inferenz{ENDUNG}.png", dpi=130)
    plt.close(fig)


def zuverlaessigkeit(ax, p, y, label, farbe, bins=8):
    p, y = np.asarray(p), np.asarray(y, float)
    gr = np.clip(np.digitize(p, np.linspace(0, 1, bins + 1)) - 1, 0, bins - 1)
    xs, ys = [], []
    for g in range(bins):
        m = gr == g
        if m.sum() >= 5:
            lo, hi = wilson(y[m].sum(), m.sum())
            ax.plot([p[m].mean()] * 2, [lo, hi], c=farbe, lw=1, alpha=0.6)
            xs.append(p[m].mean())
            ys.append(y[m].mean())
    ax.plot(xs, ys, marker="o", c=farbe, label=label)


def zeichne_kalibrierung(vw, kal, pr):
    fig, axs = plt.subplots(1, 4, figsize=(25, 6.4), gridspec_kw={"width_ratios": [1.5, 1.5, 1.3, 1]})
    farben = {"netz": "tab:red", "hand": "tab:orange", "tabelle": "grey", "logit": "tab:blue"}
    for ax, art in zip(axs[:2], ["seeds", "zellen"]):
        sub = kal[kal.teil.str.startswith(f"vorwaerts_{art}") & kal.modell.isin(farben)]
        gruppen = [(w, z) for w in ("szenario", "lage") for z in ZIELE_VW]
        br = 0.2
        for j, m in enumerate(farben):
            werte = [sub[(sub.teil == f"vorwaerts_{art}_{w}") & (sub.was == z) & (sub.modell == m)]
                     for w, z in gruppen]
            b_ = np.array([d.bss.iloc[0] for d in werte])
            lo = np.array([d.bss_lo90.iloc[0] for d in werte])
            hi = np.array([d.bss_hi90.iloc[0] for d in werte])
            x = np.arange(len(gruppen)) + (j - 1.5) * br
            ax.bar(x, b_, br, color=farben[m], label=werte[0].modell_text.iloc[0])
            ax.errorbar(x, b_, yerr=[b_ - lo, hi - b_], fmt="none", ecolor="k", lw=0.7, capsize=2)
            for xi, bi, hii in zip(x, b_, hi):
                ax.text(xi, max(bi, hii, 0) + 0.02, f"{bi:.2f}", ha="center", va="bottom", fontsize=6,
                        rotation=90)
        ax.set_xticks(range(len(gruppen)), [f"{z}\n({'Szenario bekannt' if w == 'szenario' else 'nur Lagemeldungen'})"
                                            for w, z in gruppen], fontsize=7.5, rotation=20, ha="right")
        ax.axhline(0, c="k", lw=0.6)
        ax.set_ylim(min(-0.3, np.nanmin(sub.bss_lo90) - 0.05), 1.25)
        ax.set_ylabel("Brier Skill Score (gegen Grundrate)")
        ax.set_title({"seeds": "Kreuzvalidierung nach Seeds\n(neue Läufe, bekannte Szenarien)",
                      "zellen": "Kreuzvalidierung nach Zellen\n(Szenario-Kombinationen nie gelernt)"}[art], fontsize=10)
        ax.legend(fontsize=7.5, loc="upper right")
    ax = axs[2]
    for j, (v_, farbe, text) in enumerate((("lage", "tab:cyan", "aus den 4 Lagemeldungen"),
                                          ("lage_folgen", "tab:blue", "+ Versorgungslücke, Y1, Y2"))):
        d = kal[kal.teil == f"diagnose_{v_}"].reset_index(drop=True)
        x = np.arange(len(d)) + (j - 0.5) * 0.38
        ax.bar(x, d.bss, 0.38, color=farbe, label=text)
        ax.errorbar(x, d.bss, yerr=[d.bss - d.bss_lo90, d.bss_hi90 - d.bss], fmt="none", ecolor="k", lw=0.7, capsize=2)
        for xi, r in zip(x, d.itertuples()):
            ax.text(xi, max(r.bss_hi90, 0) + 0.03, f"{r.bss:.2f}", ha="center", fontsize=6.5)
        namen = d.was
    ax.set_xticks(range(len(namen)), [w.replace(" (", "\n(").replace(" ", "\n") for w in namen], fontsize=7)
    ax.axhline(0, c="k", lw=0.7)
    ax.set_ylim(-0.3, 1.25)
    ax.set_ylabel("BSS gegen den Prior")
    ax.set_title("Diagnose: Stressor aus Beobachtungen erkennen\n(Kreuzvalidierung nach Seeds; 0 = nicht erkennbar)",
                 fontsize=10)
    ax.legend(fontsize=7.5, loc="upper right")
    ax = axs[3]
    a = pr[pr.ziel == "Y2 Stadt hoch"]
    ax.plot([0, 1], [0, 1], "k--", lw=0.8)
    ax.errorbar(a.netz_ohne_zelle, a.abm_anteil, yerr=[a.abm_anteil - a.abm_lo90, a.abm_hi90 - a.abm_anteil],
                fmt="o", ms=3, c="tab:red", alpha=0.6, elinewidth=0.6,
                label=f"Netz: {a.netz_im_intervall.sum()} von {len(a)} im Wilson-Intervall")
    ax.plot(a.logit_ohne_zelle, a.abm_anteil, "x", ms=3, c="tab:blue", alpha=0.5, label="logistische Regression")
    ax.set(xlabel="Vorhersage, Zelle beim Lernen ausgelassen", ylabel="Anteil in den 30 ABM-Läufen der Zelle")
    ax.set_title("ABM-Prüfung je Zelle (192 Zellen): P(Y2 Stadt hoch)", fontsize=10)
    ax.legend(fontsize=7.5, loc="upper left")
    fig.suptitle("Prüfung des Bayes'schen Netzes V2: Kreuzvalidierung (Intervalle aus Zellen-Bootstrap), Diagnose, "
                 "ABM-Prüfung", fontsize=13)
    fig.text(0.5, 0.01, HINWEIS, ha="center", fontsize=8.5, color="grey")
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(ERG / f"bayes_netz_kalibrierung{ENDUNG}.png", dpi=130)
    plt.close(fig)


def zeichne_modulb(netz, tab, kal_b, g, neu, haeuf):
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.6))
    ax = axs[0]
    a = tab[tab.abfrage.str.startswith("P(Y2_G1")]
    for l, farbe in (("R0", "tab:blue"), ("alle_an", "tab:red")):
        d = a[a["last"] == l]
        x = np.arange(len(d))
        ax.plot(x, d.p * 100, "o-", c=farbe, label=f"Netz, Lage {l}")
        ax.fill_between(x, d.lo90 * 100, d.hi90 * 100, color=farbe, alpha=0.15)
        ax.plot(x, d.abm_anteil * 100, "s", mfc="none", c=farbe, label=f"ABM-Anteil, Lage {l}")
    ax.set_xticks(range(4), [f"{v} %" for v in ZUST_B["Vorsorge"]])
    ax.set(xlabel="Anteil vorsorgender Personen (ohne G1; G1 behält ihren Stand)",
           ylabel=f"P(Y2 in G1 hoch, > {g[K_Y2G1][1]:.1f} h) in %", ylim=(-3, 103))
    k = kal_b.set_index("modell")
    ax.set_title("Herdenschutz: Vorsorge der anderen senkt das Risiko für G1\n"
                 f"BSS Netz {k.loc['netz', 'bss']:.2f} [{k.loc['netz', 'bss_lo90']:.2f}; {k.loc['netz', 'bss_hi90']:.2f}]"
                 f" · Tabelle {k.loc['tabelle', 'bss']:.2f} (Kreuzvalidierung nach Seeds)", fontsize=10)
    ax.legend(fontsize=8)
    ax = axs[1]
    d = tab[tab.abfrage.str.startswith("P(Vorsorge")]
    for j, (l, farbe) in enumerate((("R0", "tab:blue"), ("alle_an", "tab:red"))):
        dd = d[d["last"] == l]
        x = np.arange(3) + (j - 0.5) * 0.38
        ax.bar(x, dd.p * 100, 0.38, color=farbe, alpha=0.8, label=f"Lage {l}")
        ax.errorbar(x, dd.p * 100, yerr=[(dd.p - dd.lo90) * 100, (dd.hi90 - dd.p) * 100], fmt="none", ecolor="k",
                    capsize=2, lw=0.7)
    ax.axhline(100 * 11 / 21, c="grey", ls=":", lw=1, label="Prior (11 von 21 Stufen ≥ 50 %)")
    ax.set_xticks(range(3), ["Schlangen gering", "mittel", "hoch"])
    ax.set(ylabel="P(Vorsorge-Anteil ≥ 50 % | Schlangen) in %", ylim=(0, 105))
    ax.set_title("Diagnose: Was verraten kurze Schlangen über die Vorsorge?", fontsize=10)
    ax.legend(fontsize=8)
    txt = ("neue Kanten: " + ", ".join(f"{a}→{b} ({haeuf[(a, b)]:.0%})" for a, b in neu)) if neu else "keine neuen Kanten"
    fig.suptitle("Bayes'sches Netz für Modul B (Block A: α 0–100 % × Lage × Verteilung, Arm 1)", fontsize=12)
    fig.text(0.5, 0.01, txt + " · " + HINWEIS, ha="center", fontsize=8, color="grey")
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(ERG / f"bayes_netz_modulb{ENDUNG}.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    erg = {"hinweis": "SIMULIERT. Erkundende Bayes-Netz-Auswertung von Design A und Modul B (Modell V2); "
                      "nicht präregistriert. BSS-Werte: [Schätzer, 5 %, 95 %], Intervalle aus Zellen-Bootstrap.",
           "teil_a": teil_a(), "teil_b": teil_b(), "laufzeit_s": None}
    erg["laufzeit_s"] = round(time.time() - START)
    (ERG / f"bayes_netz_kennzahlen{ENDUNG}.json").write_text(json.dumps(erg, ensure_ascii=False, indent=1),
                                                             encoding="utf-8")
    print(f"Fertig in {time.time() - START:.0f} s. Grafiken: ergebnisse/bayes_netz_*{ENDUNG}.png")
