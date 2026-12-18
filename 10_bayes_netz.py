"""
SCHRITT 10 – Ein kleines Bayes'sches Netz für das Lagebild
==========================================================

Wozu?
-----
08_lagebild_bayes.py schätzt EINEN unbekannten Parameter (die soziale Ansteckung) aus
Schlangenlängen; das ist ein Bayes-Update eines Parameters, kein Bayes-Netz. Ein Bayes'sches
Netz (BN) geht einen Schritt weiter: Es beschreibt, wie mehrere Größen voneinander abhängen –
Ausfälle von KRITIS-Diensten (Mobilfunk, Notstrom, Wasser), Vorsorge der Haushalte, die
Warnkette, die Nachfrage nach Services, Engpässe und Versorgungslücken – und erlaubt
Schlüsse in BEIDE Richtungen:

  vorwärts     (Prognose):  "Es wird kalt und das Leitungswasser fällt aus – wie
                             wahrscheinlich gibt es eine große Versorgungslücke?"
  rückwärts    (Diagnose):  "Viele Menschen sind seit 12 h ohne Essen oder Wasser – was ist
                             wahrscheinlich die Ursache? Notstrom, Vorsorge, Herdeneffekt?"

Zielgröße seit Cs Nachtrag 10: Nach der Kalibrierung an Berlin 2025 kippt die Anlaufstelle
in keinem Szenario mehr. Der Engpass ist jetzt die Versorgung der Bevölkerung. Hauptziel
des Netzes ist deshalb die VERSORGUNGSLÜCKE: Waren bis 72 h mindestens 10 % der Bevölkerung
einmal 12 h oder länger am Stück ohne Essen oder Wasser? (abm.py: je_luecke_lang). Das
Kippen der Anlaufstelle wird nur noch zur Information gezählt.

Bezug zur Abteilung: inspiriert von ERIMap (Schneider, Halekotte, Comes, Lichte & Fiedrich
2025: "Emergency Response Inference Mapping (ERIMap): A Bayesian network-based method for
dynamic observation processing"). Wir kennen davon nur Titel und Kurzbeschreibung; hier wird
nichts davon nachgebaut. Gemeinsam ist nur die Idee, Beobachtungen in einer Krise über ein
Bayes'sches Netz zu verarbeiten. Die Abhängigkeit der Services von Strom, Notstrom, Netz und
Wasser ist inspiriert von den Service-Abhängigkeitsmodellen in PreKris (ebenfalls nur aus
der Projektbeschreibung bekannt).

Wie man ein BN solide anlegt, steht mit Quellen in report/bayes_netz_leitfaden.md. Dieses
Skript setzt die Punkte aus Abschnitt 12.3 des Leitfadens um; die Nummern [L…] unten
verweisen dorthin.

Was ist ein Bayes'sches Netz? (kurz)
------------------------------------
Ein gerichteter Graph ohne Kreise. Jeder Knoten ist eine diskrete Zufallsgröße (z. B.
"Versorgungslücke: ja/nein"). Ein Pfeil A -> B heißt: B hängt direkt von A ab.
Zu jedem Knoten gehört eine Tabelle P(Knoten | Eltern) ("bedingte Wahrscheinlichkeitstabelle",
CPT). Die gemeinsame Verteilung aller Knoten ist das Produkt dieser Tabellen:
    P(alle) = Π_Knoten P(Knoten | Eltern)
Die zentrale Annahme: Gegeben seine Eltern, hängt ein Knoten von keinem anderen Vorfahren
mehr ab. Genau diese Annahme wird unten getestet (Teil B2). Für Abfragen
("P(Kälte | Versorgungslücke)") summiert die Variablen-Elimination alle nicht
beobachteten Knoten heraus – exakt, ohne Simulation.

Aufbau des Netzes (Schichten, von Ursache zu Wirkung; Treiber wie in daten/szenario.json)
------------------------------------------------------------------------------------------
  1 Szenario     Mobilfunk     gestuft (Berlin-Kurve, Standard R0) / robust (D2)
                 Notstrom      wenig (Standard laut szenario.json) / voll
                 Wasser        Leitung fällt aus (Standard) / bleibt
                 Vorsorge      wie befragt (10 % BBK, Standard) / alle nach BBK (D1)
                 Kälte         nein / Kältewelle ab 36 h (B1)
                 Ansteckung    niedrig / mittel / hoch (sozialer Faktor; B3 = hoch)
  2 Lage zuhause Warnung verstanden (gut/schlecht)       <- Mobilfunk, Vorsorge (Batterieradio)
                 Not zuhause (keine/mittel/hoch)         <- Wasser, Vorsorge, Notstrom, Kälte
                 (Anteil der Haushalte ohne Essen oder Wasser, über die 72 h gemittelt)
  3 Nachfrage    Spitzen-Nachfrage je Service (niedrig/mittel/hoch)
                 <- Warnung, Not zuhause, Ansteckung, Kälte
  4 Engpässe     Läden überlastet (gering/mittel/hoch: Stunden mit K > 1 in Supermarkt,
                 Tankstelle, Apotheke zusammen) <- Nachfrage der Läden, Notstrom
  5 Leistung     Versorgungslücke (ja/nein, Schwelle 10 %, siehe oben)
                 <- Not zuhause, Läden überlastet, Nachfrage Anlaufstelle (Ausgabe von
                    Wasser/Essen), Ansteckung (Herdeneffekt leert Läden schneller)
                 Versorgungsverlust (gering/mittel/hoch: Fläche über der Kurve
                 1 − Versorgungsgrad) <- Läden überlastet, Not zuhause
Dazu kommen Pfeile, die die Bootstrap-Strukturprüfung (Teil B1) als stabil findet.

Annahmen und ihre Begründung
----------------------------
Struktur von Hand + Datenprüfung [L 3.1, 12.3 Nr. 6/7]
  Die Pfeile von Hand folgen dem bekannten Mechanismus in abm.py. Das kann Pfeile
  übersehen. Deshalb (1) sucht eine Hill-Climbing-Suche mit dem BIC zusätzliche Pfeile, nur
  von früheren in spätere Schichten (sonst wäre das Netz kausal nicht lesbar). (2) Diese
  Suche wird auf KANTEN_BOOTSTRAP Bootstrap-Stichproben wiederholt; nur Pfeile, die in
  mindestens 70 % der Wiederholungen auftauchen, kommen ins Netz. Eine Kante aus einer
  einzigen Suche wäre ein Zufallsbefund. (3) Jede Pfeil-Annahme und jede fehlende Kante wird
  mit einem bedingten Unabhängigkeitstest (G-Test) geprüft, mit Effektgröße (bedingte
  Mutual Information), weil bei vielen Läufen fast alles "signifikant" wird.
Höchstens 4 Eltern je Knoten [L 3.5, 12.3 Nr. 4]
  Die Zahl der Tabellenzeilen wächst mit dem Produkt der Elternstufen. Faustregel der
  Literatur: etwa drei, höchstens vier Eltern. Die Fallzahl je Tabellenzeile wird berichtet.
Dirichlet-Prior (BDeu) mit ESS = 5 [L 5.1/5.2, 12.3 Nr. 12]
  Verhindert 0 %/100 % bei seltenen Kombinationen ("unmöglich" würde jede Diagnose
  auslöschen). ESS = 5 heißt: so viel gleichverteiltes Vorwissen wie 5 Fallakten, verteilt
  über alle Tabellenzeilen eines Knotens. Geprüft wird ESS 1, 5 und 10.
Diskretisierung [L 4, 12.3 Nr. 3]
  Stufengrenzen nur aus den Lern-Daten (sonst sickert Prüf-Information ein).
  Nachfrage, Läden, Versorgungsverlust: Terzile (gleich viele Fälle je Stufe; es gibt keine
  fachliche Schwelle). Warnung: Median-Teilung (eine feste 80-%-Schwelle ließ "gut" leer).
  Not zuhause: FACHLICHE Grenze. Alle Läufe mit BBK-Vorsorge haben exakt 0 (BBK-Haushalte
  haben Vorrat für 10 Tage). Terzile über diese Punktmasse machten "gering" zu einem anderen
  Wort für "BBK". Jetzt: "keine" = praktisch kein Haushalt in Not (≤ 0,1 %), "mittel"/"hoch"
  = Median-Teilung der Läufe mit Not. Dass "keine Not" trotzdem fast nur mit BBK vorkommt,
  ist dann eine Eigenschaft des ABM, kein Artefakt; die Diagnose der Vorsorge wird deshalb
  zusätzlich OHNE "Not zuhause" als Beobachtung geprüft.
Versuchsplan (Wurzel-Priors) [L 8, 12.3 Nr. 10]
  Je 50 % für die fünf Schalter, θ gleichverteilt 0,3–3. Begründung: 50 % heißt "vorher
  keine Ahnung"; so kommt jede Kombination ähnlich oft vor. θ gleichverteilt, damit auch
  der Bereich des Herdeneffekts (B3: θ = 2) oft genug vorkommt; mit dem Prior aus 08
  (log-normal, Median 1) wären hohe Werte selten und ihre Tabellenzeilen kaum lernbar. Folge: Diagnosen ("wie wahrscheinlich ist hohe Ansteckung?")
  gelten für diesen Versuchsplan. 08 meint mit "θ" eine andere Prior-Verteilung.

Prüfung [L 6, 12.3 Nr. 1, 5, 8, 9, 11]
---------------------------------------
- 5-fache Kreuzvalidierung: In jeder Falte werden Stufengrenzen, Strukturprüfung und
  Tabellen NEU aus den vier Lern-Falten bestimmt und auf der fünften geprüft. So ist keine
  Entscheidung von den Prüfdaten beeinflusst.
- Gütemaße: Brier, Brier Skill Score (BSS, gegen die Grundrate), Log-Score, AUC,
  Kalibrierungsdiagramm und Kalibrierungs-Steigung. Alle mit 90-%-Bootstrap-Intervall
  über die Läufe; der Unterschied Netz − Tabelle mit gepaartem Intervall.
- Vergleich: ergänztes Netz, Netz von Hand, "Tabelle direkt" (Häufigkeit je Kombination
  der Ursachen; braucht keine Struktur) und Grundrate. Bei VOLL beobachteten Ursachen kann
  ein Netz die Tabelle nur einholen, nicht schlagen. Sein Nutzen: Diagnose (rückwärts) und
  Schlüsse aus Teilwissen, wenn nur ein Teil der Lage bekannt ist.
- Direkte ABM-Prüfung der Vorwärts-Tabelle: Für jedes benannte Szenario werden neue
  ABM-Läufe gerechnet (θ wie im Netz: über den Versuchsplan gemittelt bzw. aus der Stufe
  "hoch") und die Häufigkeit mit Wilson-Intervall neben die Netz-Vorhersage gestellt.
- Parameter-Unsicherheit: 90-%-Spanne jeder Abfrage aus einem Bootstrap der Tabellen.
- Direkte Effekte im ABM: Weil die Schalter zufällig gezogen sind, ist der Unterschied
  zwischen "an" und "aus" ein kausaler Effekt (gemittelt über die übrigen Schalter). Er wird
  mit Intervall berichtet und mit dem Effekt im Netz verglichen. So sieht man z. B., ob
  Wasser im Netz keine Wirkung hat, weil das ABM keine hat oder weil die Stufen sie verwischen.

Was die Prüfung zeigt (Endlauf 17.12.2026 nach Cs Nachtrag 11, Szenario-Leiter R0/B/D, Gitter)
---------------------------------------------------------------------------------------------
- Versorgungslücke in 30 % der Läufe des Versuchsplans; die Anlaufstelle kippt nie.
- Vorwärts (5-fache Kreuzvalidierung, BSS mit 90-%-Intervall): Tabelle direkt 0,91
  [0,90; 0,93], Netz von Hand 0,87 [0,85; 0,89], Netz ergänzt 0,85 [0,83; 0,87].
  Netz ergänzt − Tabelle: −0,064 [−0,083; −0,048]. ESS 1/5/10 ändert nichts.
  Ehrlich: Die BIC-Ergänzung verbessert hier die Vorhersage der Zielgröße NICHT. Der BIC
  bewertet die Passung aller Knoten zusammen, nicht die Vorhersage eines einzelnen; er
  entfernt z. B. den Pfeil Nachfrage Anlaufstelle -> Lücke, der für die Vorhersage etwas
  bringt. (Nach Nachtrag 10 war es umgekehrt; die Wahl hängt am Modellstand.) Bei voll
  bekanntem Szenario bleibt die Tabelle das beste einfache Werkzeug; das Netz lohnt sich
  für Diagnose und Teilwissen.
- Stabil ergänzt (≥ 99 %): Notstrom -> Nachfrage an allen vier Stellen (dunkle Läden lenken
  um), Mobilfunk -> Nachfrage Anlaufstelle (Information/Notruf nur noch dort),
  Ansteckung -> Versorgungsverlust.
- Direkte ABM-Prüfung: 25 von 32 Netz-Werten liegen im 90-%-Intervall neuer ABM-Läufe,
  mittlere Abweichung 2,5 Prozentpunkte. Größte Abweichung: "Notstrom voll" (Netz 21 %,
  ABM 40 %), weil Notstrom nur über die Nachfrage-Stufen auf die Lücke wirkt.
- Diagnose ohne "Not zuhause": Notstrom 0,86, Vorsorge 0,85, Ansteckung 0,22, Mobilfunk
  0,15, Wasser und Kälte 0. Mit "Not zuhause" werden Notstrom und Vorsorge perfekt (1,0),
  weil dieser Knoten sie im ABM praktisch festlegt. Wasser und Kälte haben schon im ABM
  keinen erkennbaren Effekt auf Lücke oder Not (direkte Effekte, Intervalle um 0).

Grenzen
-------
- Zeit fehlt: Das Netz fasst 72 h in einen Zustand zusammen (statisches BN). Für ein
  stündliches Lagebild bräuchte man ein dynamisches BN.
- Diskretisieren kostet Information (z. B. Nachfrage in drei Stufen).
- Perfektes Modell: Gelernt und geprüft wird an derselben simulierten Welt (interne
  Validierung). Echte Lagemeldungen wären unschärfer.
- Die Parameter des ABM selbst sind fest; ihre Unsicherheit steckt nicht im Netz.

ALLE DATEN SIND SIMULIERT. Die Zahlen zeigen, wie die Methode funktioniert, nicht wie
sich echte Menschen oder echte Infrastrukturen verhalten.

Erzeugt in ergebnisse/:
  bayes_netz_struktur.png      – das Netz als Grafik (Schichten, Pfeile, Bootstrap-Häufigkeit)
  bayes_netz_inferenz.png      – vorwärts: Risiko je Szenario; rückwärts: Diagnose (mit Spannen)
  bayes_netz_kalibrierung.png  – Kreuzvalidierung, Diagnose-Güte, direkte ABM-Prüfung
  bayes_netz_vorwaerts.csv, bayes_netz_diagnose.csv   – Abfragen mit 90-%-Spannen
  bayes_netz_kalibrierung.csv  – Gütemaße mit 90-%-Intervallen (Kreuzvalidierung)
  bayes_netz_kanten.csv        – Bootstrap-Häufigkeit jeder möglichen Zusatzkante
  bayes_netz_unabhaengigkeit.csv – G-Tests: Pfeile von Hand und fehlende Kanten
  bayes_netz_zellen.csv        – Fallzahl je Tabellenzeile (CPT) je Knoten
  bayes_netz_direkte_effekte.csv – Effekt jedes Schalters im ABM und im Netz
  bayes_netz_abm_pruefung.csv  – Netz-Vorhersage gegen neue ABM-Läufe je Szenario
  bayes_netz_faelle.csv        – alle simulierten "Fallakten" (Knotenwerte je Lauf)

Starten:  .venv/bin/python 10_bayes_netz.py            (Laufzeit am Ende der Ausgabe)
          .venv/bin/python 10_bayes_netz.py --schnell  (Rauchtest, Endung _rauchtest)
Benötigt pgmpy (in requirements.txt).
"""
import logging
import multiprocessing as mp
import sys
import time
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                    # ohne Fenster, nur Dateien schreiben
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
import pandas as pd
from scipy.stats import chi2, norm
import statsmodels.api as sm

warnings.filterwarnings("ignore", category=FutureWarning)   # pgmpy kündigt Umbenennungen an
warnings.filterwarnings("ignore", category=UserWarning)
logging.getLogger("pgmpy").setLevel(logging.ERROR)
from pgmpy.base import DAG
from pgmpy.causal_discovery import ExpertKnowledge
from pgmpy.estimators import HillClimbSearch
from pgmpy.inference import VariableElimination
from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.parameter_estimator import DiscreteBayesianEstimator

# Nur Funktionen aus abm.py werden benutzt; abm.py selbst wird hier nicht verändert.
import abm
from abm import lade, services_mit_kapazitaet, simuliere, szenario_zusammenbauen

START = time.time()
SCHNELL = "--schnell" in sys.argv
ERG = Path(__file__).parent / "ergebnisse"
ERG.mkdir(exist_ok=True)
ENDUNG = "_rauchtest" if SCHNELL else ""
HINWEIS = ("Simulierte Daten · CPTs aus ABM-Läufen gelernt · von ERIMap inspirierte, "
           "stark vereinfachte Idee" + (" · RAUCHTEST" if SCHNELL else ""))

# Gitter statt synthetischer Bevölkerung (Nachtrag 11): Dieses Skript braucht tausende
# ABM-Läufe (Ensemble bzw. Fallakten). Mit allen 56.060 Einwohnern von Sankt Augustin würde
# das Stunden dauern. Die Methode lässt sich am 2.500-Agenten-Gitter mit demselben
# Mechanismus und denselben Szenarien zeigen; Anteile und Wahrscheinlichkeiten sind je
# Einwohner gerechnet und damit vergleichbar. Deshalb schalten wir den Bevölkerungsmodus
# ausdrücklich AUS, auch wenn ABM_BEVOELKERUNG=1 gesetzt ist.
if hasattr(abm, "bevoelkerung_aktivieren"):
    abm.bevoelkerung_aktivieren(False)
param, personen = lade()
SERVICES = services_mit_kapazitaet(param)          # einkaufen, tanken, apotheke_arzt, anlaufstelle
KIPP_SERVICES = list(abm.KIPP_SERVICES)            # seit Nachtrag 9: ["anlaufstelle"]
LAEDEN = [s for s in SERVICES if s not in KIPP_SERVICES]
KAP_NORMAL = szenario_zusammenbauen({})["kapazitaet"]   # normale Kapazität je Service

# -------------------------------------------------------------------------------------
# Versuchsplan: wie die Szenario-Knoten in den ABM-Läufen gezogen werden.
# Der Standardwert jedes Schalters ist das Grundszenario R0 aus daten/szenario.json (Szenario-Leiter seit Nachtrag 11);
# die Alternative ist jeweils ein Override für abm.simuliere().
# -------------------------------------------------------------------------------------
_S = abm.szenarien_laden()
ALTERNATIVE = {
    "Mobilfunk": dict(_S["D2"]["abm"]) if "D2" in _S else {"netz_kurve": [[0, 1.0], [72, 1.0]]},
    "Notstrom": {"notstrom_anteil": {s: 1.0 for s in SERVICES}, "notstrom_stunden": None},
    "Wasser": {"wasser_kurve": [[0, 1.0]]},
    "Vorsorge": dict(_S["D1"]["abm"]) if "D1" in _S else {"bbk_vorsorge": True},
    "Kaelte": dict(_S["B1"]["abm"]) if "B1" in _S else {"kaelte_ab": 36},
}
P_SCHALTER = 0.5                                  # je 50 %: Alternative statt Standard
THETA_MIN, THETA_MAX = 0.3, 3.0                   # θ gleichverteilt (Begründung im Kopf)
THETA_GRENZEN = (1.0, 1.75)                       # niedrig < 1 ≤ mittel < 1,75 ≤ hoch (B3 = 2)
LAEUFE = 400 if SCHNELL else 2000                 # alle für Kreuzvalidierung und Endnetz
PRUEF_LAEUFE = 20 if SCHNELL else 60              # neue ABM-Läufe je benanntem Szenario
PROZESSE = max(1, min(8, (mp.cpu_count() or 2) - 1))
WARNUNG_STUNDE = 24                               # "verstanden bis 24 h"

# Einstellungen der Statistik (Begründungen im Kopf)
MAX_ELTERN = 4                    # Faustregel: höchstens 3–4 Eltern je Knoten
ESS = 5                           # Dirichlet-Prior (BDeu), "Vorwissen" wie 5 Fallakten
ESS_PRUEFEN = (1, 5, 10)          # Sensitivität
KANTEN_BOOTSTRAP = 30 if SCHNELL else 100      # Wiederholungen der Struktursuche (Endnetz)
KANTEN_BOOTSTRAP_FALTE = 10 if SCHNELL else 30  # ... innerhalb jeder Falte
KANTEN_SCHWELLE = 0.7             # Kante gilt als stabil ab 70 % der Wiederholungen
FALTEN = 5                        # Kreuzvalidierung
GUETE_BOOTSTRAP = 300 if SCHNELL else 1000     # für Intervalle der Gütemaße
PARAM_BOOTSTRAP = 20 if SCHNELL else 100       # für Spannen der Abfragen
NOT_NULL = 0.001                  # "keine Not": höchstens 0,1 % der Haushalte
# Zielgröße "Versorgungslücke = ja": mindestens 10 % der Bevölkerung waren bis 72 h einmal
# ≥ 12 h am Stück ohne Essen oder Wasser. ANNAHME (keine Quelle): Jede/r Zehnte ist eine
# Größenordnung, bei der die Gefahrenabwehr flächig versorgen muss; im ABM trennt die
# Schwelle R0 (≈ 26–30 %) von D1 (≈ 0 %). Die Wahl wird im Bericht als Annahme genannt.
LUECKE_SCHWELLE = 0.10

# Knotennamen (kurz, weil sie in Tabellen und Grafiken stehen)
K_NETZ, K_NOTSTROM, K_WASSER, K_VORSORGE, K_KAELTE, K_SOZIAL = (
    "Mobilfunk", "Notstrom", "Wasser", "Vorsorge", "Kaelte", "Ansteckung")
SCHALTER = [K_NETZ, K_NOTSTROM, K_WASSER, K_VORSORGE, K_KAELTE]
URSACHEN = SCHALTER + [K_SOZIAL]
K_WARNUNG, K_NOT = "Warnung", "Not_zuhause"
K_NACHFRAGE = {s: f"Nachfrage_{s}" for s in SERVICES}
K_LUECKE, K_LAEDEN, K_VERSORGUNG = "Versorgungsluecke", "Laeden_ueberlastet", "Versorgung"
STUFEN3 = ["gering", "mittel", "hoch"]

ZUSTAENDE = {
    K_NETZ: ["gestuft", "robust"],          # Index 0 = Standard (R0), 1 = Alternative
    K_NOTSTROM: ["wenig", "voll"],
    K_WASSER: ["faellt_aus", "bleibt"],
    K_VORSORGE: ["wie_befragt", "BBK"],
    K_KAELTE: ["nein", "ja"],
    K_SOZIAL: ["niedrig", "mittel", "hoch"],
    K_WARNUNG: ["gut", "schlecht"],
    K_NOT: ["keine", "mittel", "hoch"],
    **{K_NACHFRAGE[s]: ["niedrig", "mittel", "hoch"] for s in SERVICES},
    K_LUECKE: ["nein", "ja"],
    K_LAEDEN: STUFEN3,
    K_VERSORGUNG: STUFEN3,                  # Versorgungsverlust
}

# Die Pfeile des Netzes von Hand (Eltern -> Kind), aus dem Mechanismus in abm.py.
KANTEN = [(K_NETZ, K_WARNUNG),             # ohne Netz keine App/Cell Broadcast
          (K_VORSORGE, K_WARNUNG),         # BBK: Batterieradio für alle
          (K_WASSER, K_NOT),               # ohne Leitungswasser zehrt man vom Vorrat
          (K_VORSORGE, K_NOT),             # BBK: 10 Tage Essen und Wasser
          (K_NOTSTROM, K_NOT),             # Läden ohne Strom -> man bekommt weniger nach
          (K_KAELTE, K_NOT),               # Kälte: schnellerer Verbrauch
          (K_NOT, K_LUECKE),               # wer zuhause nichts hat, ...
          (K_LAEDEN, K_LUECKE),            # ... und in überlasteten Läden nichts bekommt
          (K_NACHFRAGE["anlaufstelle"], K_LUECKE),   # Anlaufstelle gibt Wasser/Essen aus
          (K_SOZIAL, K_LUECKE),            # Herdeneffekt: Läden schneller leer
          (K_NOTSTROM, K_LAEDEN),          # Kapazität der Läden hängt am Notstrom
          (K_LAEDEN, K_VERSORGUNG), (K_NOT, K_VERSORGUNG)]
for s in SERVICES:
    KANTEN += [(K_WARNUNG, K_NACHFRAGE[s]),        # verstandene Warnung -> man handelt
               (K_NOT, K_NACHFRAGE[s]),            # wer nichts mehr hat, muss los
               (K_SOZIAL, K_NACHFRAGE[s]),         # Nachbarn sehen Schlangen -> gehen auch
               (K_KAELTE, K_NACHFRAGE[s])]         # Kälte: Wärmestube, Arzt, Abreise
for s in LAEDEN:
    KANTEN.append((K_NACHFRAGE[s], K_LAEDEN))

# Pflichtkanten: die Teilmenge der Pfeile von Hand, die im ABM sicher so wirken (feste
# Regel im Code, nicht Verhalten). Alle übrigen Pfeile von Hand sind nur VORSCHLÄGE: Die
# Strukturprüfung startet mit ihnen, darf sie aber wieder entfernen, wenn die Daten sie
# nicht stützen. Grund: Mit höchstens 4 Eltern ist für einen stärkeren Pfeil nur Platz,
# wenn ein schwacher geht (z. B. wirkt Notstrom im ABM viel stärker auf die Nachfrage
# als die Kälte).
KANTEN_PFLICHT = [(K_NETZ, K_WARNUNG), (K_VORSORGE, K_WARNUNG), (K_VORSORGE, K_NOT),
                  (K_NOT, K_LUECKE), (K_LAEDEN, K_LUECKE), (K_NOTSTROM, K_LAEDEN),
                  (K_LAEDEN, K_VERSORGUNG), (K_NOT, K_VERSORGUNG)]
KANTEN_VORSCHLAG = [k for k in KANTEN if k not in KANTEN_PFLICHT]

# Schichten (Ursache -> Wirkung). Zusatzpfeile nur von einer früheren in eine spätere Schicht.
SCHICHTEN = [URSACHEN, [K_WARNUNG, K_NOT], [K_NACHFRAGE[s] for s in SERVICES],
             [K_LAEDEN], [K_LUECKE, K_VERSORGUNG]]
KANDIDATEN = [(a, b) for i, sa in enumerate(SCHICHTEN) for sb in SCHICHTEN[i + 1:]
              for a in sa for b in sb if (a, b) not in KANTEN]


# =====================================================================================
# A) Fallakten: ABM-Läufe mit zufälligen Szenarien
# =====================================================================================
def stufe(wert, grenzen, namen):
    """Ordnet einen Zahlenwert einer Stufe zu (grenzen aufsteigend, len(namen) = len(grenzen)+1).
    side="left": Ein Wert genau auf der Grenze zählt zur unteren Stufe."""
    return namen[int(np.searchsorted(grenzen, wert, side="left"))]


def szenario_aus_schaltern(schalter, theta):
    """Baut aus den gezogenen Schaltern (0 = Standard, 1 = Alternative) die Overrides."""
    sz = {}
    for name, an in zip(SCHALTER, schalter):
        if an:
            sz.update(ALTERNATIVE[name])
    sz["sozial_faktor"] = theta          # B3/D4 o. ä. dürfen θ nicht überschreiben
    return sz


def ein_lauf(aufgabe):
    """Ein ABM-Lauf für ein gezogenes Szenario. Gibt die Fallakte als Dictionary zurück:
    die Szenario-Knoten und die gemessenen Rohwerte (die Stufen kommen später)."""
    lauf_nr, schalter, theta, seed = aufgabe
    df = simuliere(param, personen, szenario_aus_schaltern(schalter, theta), seed=seed)
    akte = {"lauf": lauf_nr, "theta": theta}
    for name, an in zip(SCHALTER, schalter):
        akte[name] = ZUSTAENDE[name][an]
    akte["verstanden_24h"] = float(df["anteil_verstanden"].iloc[min(WARNUNG_STUNDE, len(df)) - 1])
    # Not zuhause: Anteil ohne Essen plus Anteil ohne Wasser, über die Stunden gemittelt
    ohne_wasser = df["anteil_ohne_wasser"] if "anteil_ohne_wasser" in df else 0
    akte["not_zuhause"] = float((df["anteil_ohne_vorrat"] + ohne_wasser).mean())
    # Versorgungsverlust in "Bevölkerungs-Stunden": Fläche über der Versorgungskurve
    akte["versorgungsverlust_h"] = float((1 - df["versorgungsgrad"]).sum())
    akte["gekippt"] = bool(abm.gekippt(df))           # Anlaufstelle (nur zur Information)
    # Hauptzielgröße seit Nachtrag 10: Anteil der Bevölkerung, der bis 72 h mindestens
    # einmal ≥ 12 h am Stück ohne Essen oder Wasser war (abm.py: je_luecke_lang)
    akte["luecke_lang"] = float(df["je_luecke_lang"].iloc[-1]) if "je_luecke_lang" in df else np.nan
    akte["versorgungsgrad_min"] = float(df["versorgungsgrad"].min())
    akte["laeden_ueber_h"] = int(sum((df[f"kritikalitaet_{s}"] > 1).sum() for s in LAEDEN))
    for s in SERVICES:
        akte[f"spitze_{s}"] = float(df[f"nachfrage_{s}"].max() / KAP_NORMAL[s])
    return akte


def ziehe_szenarien(n, rng, start_nr=0, seed0=200_000):
    """Versuchsplan: jeder Schalter und θ unabhängig gezogen."""
    schalter = (rng.random((n, len(SCHALTER))) < P_SCHALTER).astype(int)
    theta = rng.uniform(THETA_MIN, THETA_MAX, n)
    return [(start_nr + i, tuple(schalter[i]), round(float(theta[i]), 3), seed0 + start_nr + i)
            for i in range(n)]


def terzile(x):
    """Grenzen für drei gleich große Gruppen."""
    return tuple(np.quantile(x, [1 / 3, 2 / 3]))


def grenzen_bestimmen(L):
    """Alle Stufengrenzen NUR aus den Lern-Läufen L (Begründungen im Kopf)."""
    positiv = L.loc[L.not_zuhause > NOT_NULL, "not_zuhause"]
    med_pos = float(np.median(positiv)) if len(positiv) else NOT_NULL * 2
    return {"warnung": float(np.median(L["verstanden_24h"])),
            "not": (NOT_NULL, med_pos),
            "laeden": terzile(L["laeden_ueber_h"]), "verlust": terzile(L["versorgungsverlust_h"]),
            **{s: terzile(L[f"spitze_{s}"]) for s in SERVICES}}


def diskretisieren(roh, g):
    """Aus den Rohwerten der Fallakten die Knotenzustände machen (g = Grenzen aus den Lern-Läufen)."""
    d = pd.DataFrame({k: roh[k].to_numpy() for k in SCHALTER})
    d[K_SOZIAL] = [stufe(t, THETA_GRENZEN, ZUSTAENDE[K_SOZIAL]) for t in roh["theta"]]
    d[K_WARNUNG] = np.where(roh["verstanden_24h"].to_numpy() >= g["warnung"], "gut", "schlecht")
    d[K_NOT] = [stufe(x, g["not"], ZUSTAENDE[K_NOT]) for x in roh["not_zuhause"]]
    for s in SERVICES:
        d[K_NACHFRAGE[s]] = [stufe(x, g[s], ZUSTAENDE[K_NACHFRAGE[s]]) for x in roh[f"spitze_{s}"]]
    d[K_LUECKE] = np.where(roh["luecke_lang"].to_numpy() >= LUECKE_SCHWELLE, "ja", "nein")
    d[K_LAEDEN] = [stufe(x, g["laeden"], STUFEN3) for x in roh["laeden_ueber_h"]]
    d[K_VERSORGUNG] = [stufe(x, g["verlust"], STUFEN3) for x in roh["versorgungsverlust_h"]]
    return d


# =====================================================================================
# B) Struktur und Tabellen lernen
# =====================================================================================
def lerne_netz(daten, kanten=None, ess=ESS):
    """Struktur aus `kanten` (Standard: von Hand), Tabellen aus den Daten mit Dirichlet-Prior
    (BDeu): Posterior-Mittel (n + α) / (N + Σα), α = ess / (Zeilen · Stufen)."""
    netz = DiscreteBayesianNetwork(KANTEN if kanten is None else kanten)
    netz.add_nodes_from(ZUSTAENDE)
    netz.fit(daten, estimator=DiscreteBayesianEstimator(
        state_names=ZUSTAENDE, prior_type="BDeu", equivalent_sample_size=ess))
    return netz


def bic_suche(daten):
    """Eine Hill-Climbing-Suche mit BIC (Passung minus ½·Parameterzahl·ln n).
    Start: alle Pfeile von Hand. Pflichtkanten bleiben; Vorschlagskanten darf die Suche
    entfernen; neue Pfeile nur aus KANDIDATEN (vorwärts zwischen Schichten); höchstens
    MAX_ELTERN Eltern. Zurück: alle Kanten außer den Pflichtkanten."""
    wissen = ExpertKnowledge(required_edges=KANTEN_PFLICHT, search_space=KANTEN + KANDIDATEN)
    start = DAG(KANTEN)
    start.add_nodes_from(ZUSTAENDE)
    dag = HillClimbSearch(daten).estimate(scoring_method="bic-d", start_dag=start,
                                          expert_knowledge=wissen, max_indegree=MAX_ELTERN,
                                          show_progress=False)
    return [k for k in dag.edges() if k not in KANTEN_PFLICHT]


def kanten_bootstrap(daten, wiederholungen, rng):
    """Stabilität der Struktur: Suche auf Bootstrap-Stichproben wiederholen und zählen, wie
    oft jede Kante (Vorschlag von Hand oder neuer Kandidat) im Ergebnis steht. Ins Netz
    kommt eine Kante ab KANTEN_SCHWELLE. Hätte ein Knoten dann mehr als MAX_ELTERN Eltern,
    bleiben die häufigsten. Zurück: (gewählte Kanten ohne Pflichtkanten, Häufigkeit)."""
    zaehler = dict.fromkeys(KANTEN_VORSCHLAG + KANDIDATEN, 0)
    n = len(daten)
    for _ in range(wiederholungen):
        stichprobe = daten.iloc[rng.integers(0, n, n)].reset_index(drop=True)
        for k in bic_suche(stichprobe):
            zaehler[k] += 1
    haeufigkeit = pd.Series(zaehler, dtype=float) / wiederholungen
    stabil = haeufigkeit[haeufigkeit >= KANTEN_SCHWELLE].sort_values(ascending=False)
    eltern = {k: sum(1 for a, b in KANTEN_PFLICHT if b == k) for k in ZUSTAENDE}
    gewaehlt = []
    for (a, b) in stabil.index:
        if eltern[b] < MAX_ELTERN:
            gewaehlt.append((a, b))
            eltern[b] += 1
    return gewaehlt, haeufigkeit


def g_test(d, x, y, z):
    """Bedingter Unabhängigkeitstest X ⊥ Y | Z (G-Test = Likelihood-Quotienten-Test).
    G = 2 · Σ n_xyz · ln(n_xyz · n_z / (n_xz · n_yz)), Freiheitsgrade aus den belegten
    Schichten. Effektgröße: bedingte Mutual Information CMI = G / (2N) in nats
    (0 = unabhängig). Bei vielen Läufen zählt die Effektgröße mehr als der p-Wert."""
    tab = d.groupby(list(z) + [x, y], observed=True).size() if z else d.groupby([x, y]).size()
    G, df = 0.0, 0
    schichten = tab.groupby(level=list(range(len(z)))) if z else [(None, tab)]
    for _, t in schichten:
        m = t.unstack(fill_value=0).to_numpy(float) if not z else \
            t.droplevel(list(range(len(z)))).unstack(fill_value=0).to_numpy(float)
        m = m[m.sum(1) > 0][:, m.sum(0) > 0]
        if m.shape[0] < 2 or m.shape[1] < 2:
            continue
        erw = m.sum(1, keepdims=True) * m.sum(0, keepdims=True) / m.sum()
        nz = m > 0
        G += 2 * (m[nz] * np.log(m[nz] / erw[nz])).sum()
        df += (m.shape[0] - 1) * (m.shape[1] - 1)
    p = chi2.sf(G, df) if df > 0 else np.nan
    return G, df, p, G / (2 * len(d))


def p_zustand(inferenz, knoten, zustand, evidenz):
    """P(knoten = zustand | evidenz) per Variablen-Elimination (exakt)."""
    erg = inferenz.query([knoten], evidence=evidenz, show_progress=False)
    return float(erg.values[erg.state_names[knoten].index(zustand)])


# =====================================================================================
# Gütemaße
# =====================================================================================
EPS = 1e-6


def auc(p, y):
    """Fläche unter der ROC-Kurve: Wahrscheinlichkeit, dass ein zufälliger Fall MIT
    Ereignis eine höhere Vorhersage bekommt als einer OHNE (0,5 = Raten, 1 = perfekt)."""
    p, y = np.asarray(p), np.asarray(y, bool)
    if y.all() or (~y).all():
        return np.nan
    r = pd.Series(p).rank().to_numpy()
    return (r[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum())


def brier(p, y):
    return float(np.mean((np.asarray(p) - np.asarray(y, float)) ** 2))


def log_score(p, y):
    """Mittlere negative Log-Wahrscheinlichkeit des Eingetretenen (kleiner = besser)."""
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return float(-np.mean(np.where(np.asarray(y, bool), np.log(p), np.log(1 - p))))


def kalibrierungs_steigung(p, y):
    """Logistische Nachkalibrierung: logit P(y) = a + b · logit(p). Gut kalibriert: b ≈ 1
    (b < 1 = zu extreme Vorhersagen, b > 1 = zu zaghafte). Dazu "calibration in the large":
    mittlere Vorhersage minus beobachtete Häufigkeit (0 = im Mittel richtig)."""
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    y = np.asarray(y, float)
    if y.min() == y.max():
        return np.nan, float(p.mean() - y.mean())
    try:
        fit = sm.GLM(y, sm.add_constant(np.log(p / (1 - p))), family=sm.families.Binomial()).fit()
        return float(fit.params[1]), float(p.mean() - y.mean())
    except Exception:                                   # z. B. perfekte Trennung
        return np.nan, float(p.mean() - y.mean())


def intervall(werte):
    """90-%-Perzentil-Intervall."""
    w = np.asarray(werte, float)
    w = w[np.isfinite(w)]
    return (np.quantile(w, 0.05), np.quantile(w, 0.95)) if len(w) else (np.nan, np.nan)


def wilson(k, n, z=1.645):
    """90-%-Wilson-Intervall für einen Anteil k/n (auch bei 0 % oder 100 % sinnvoll)."""
    if n == 0:
        return np.nan, np.nan
    p = k / n
    mitte = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    halb = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return mitte - halb, mitte + halb


# =====================================================================================
# Vorhersagen für eine Prüf-Falte
# =====================================================================================
# Beobachtbare Folgen für die Diagnose. Variante "ohne Not": weil "Not zuhause = keine"
# im ABM fast nur mit BBK-Vorsorge vorkommt, wäre die Vorsorge-Diagnose sonst trivial.
BEOB_MIT_NOT = [K_LUECKE, K_LAEDEN, K_NOT, K_VERSORGUNG, K_WARNUNG]
BEOB_OHNE_NOT = [K_LUECKE, K_LAEDEN, K_VERSORGUNG, K_WARNUNG]
# Was wir diagnostizieren wollen: die "ungünstige" Ausprägung jeder Ursache
ZIEL = {K_NETZ: "gestuft", K_NOTSTROM: "wenig", K_WASSER: "faellt_aus",
        K_VORSORGE: "wie_befragt", K_KAELTE: "ja", K_SOZIAL: "hoch"}
ZIEL_LESBAR = {K_NETZ: "Mobilfunk gestuft", K_NOTSTROM: "Notstrom wenig",
               K_WASSER: "Wasser fällt aus", K_VORSORGE: "keine BBK-Vorsorge",
               K_KAELTE: "Kältewelle", K_SOZIAL: "Ansteckung hoch"}


def vorhersagen(lern, test, netze):
    """Vorwärts: P(Versorgungslücke | alle sechs Ursachen) aus jedem Netz in `netze`, aus der Tabelle
    direkt (Laplace +1/+2) und als Grundrate. Rückwärts: P(Ursache | Folgen) aus dem
    Hauptnetz netze["netz"], mit und ohne "Not zuhause"."""
    inf = {m: VariableElimination(n) for m, n in netze.items()}
    grund = float(np.mean(lern[K_LUECKE] == "ja"))
    tabelle = lern.groupby(URSACHEN)[K_LUECKE].agg(lambda s: ((s == "ja").sum() + 1) / (len(s) + 2))
    vw, cache = [], {}
    for _, z in test.iterrows():
        ev = {k: z[k] for k in URSACHEN}
        schl = tuple(ev.values())
        if schl not in cache:
            cache[schl] = {f"p_{m}": p_zustand(i, K_LUECKE, "ja", ev) for m, i in inf.items()}
            cache[schl]["p_tabelle"] = float(tabelle.get(schl, 0.5))
        vw.append({"lauf": z["lauf"], "eingetreten": z[K_LUECKE] == "ja", **cache[schl],
                   "p_grundrate": grund})
    rw, cache = [], {}
    for variante, beob in (("mit_not", BEOB_MIT_NOT), ("ohne_not", BEOB_OHNE_NOT)):
        for _, z in test.iterrows():
            ev = {k: z[k] for k in beob}
            for k, w in ZIEL.items():
                schl = (variante, tuple(ev.values()), k)
                if schl not in cache:
                    cache[schl] = p_zustand(inf["netz"], k, w, ev)
                rw.append({"lauf": z["lauf"], "variante": variante, "ursache": k,
                           "eingetreten": z[k] == w, "p_netz": cache[schl],
                           "p_prior": float(np.mean(lern[k] == w))})
    return pd.DataFrame(vw), pd.DataFrame(rw)


# Benannte Szenarien für die Vorwärts-Tabelle (Evidenz auf den Szenario-Knoten).
# Nicht genannte Schalter stehen auf dem Standard (R0); Ansteckung wird, wenn nicht
# genannt, über den Versuchsplan gemittelt (θ gleichverteilt 0,3–3).
R0 = {K_NETZ: "gestuft", K_NOTSTROM: "wenig", K_WASSER: "faellt_aus", K_VORSORGE: "wie_befragt",
      K_KAELTE: "nein"}
VORWAERTS_SZENARIEN = {
    "R0 Grundszenario": R0,
    "B1 Kältewelle": {**R0, K_KAELTE: "ja"},
    "B3 Herdeneffekt (Ansteckung hoch)": {**R0, K_SOZIAL: "hoch"},
    "B1 + B3 Kälte und Herdeneffekt": {**R0, K_KAELTE: "ja", K_SOZIAL: "hoch"},
    "D1 Vorsorge nach BBK": {**R0, K_VORSORGE: "BBK"},
    "D2 Robuster Mobilfunk": {**R0, K_NETZ: "robust"},
    "Notstrom voll (alle Läden)": {**R0, K_NOTSTROM: "voll"},
    "Wasser bleibt": {**R0, K_WASSER: "bleibt"},
}
FAELLE = {
    "nichts beobachtet (Prior)": {},
    "Versorgungslücke": {K_LUECKE: "ja"},
    "Läden stark überlastet": {K_LAEDEN: "hoch"},
    "Not zuhause hoch": {K_NOT: "hoch"},
    "Versorgungsverlust hoch": {K_VERSORGUNG: "hoch"},
    "Versorgungslücke,\nWarnung schlecht verstanden": {K_LUECKE: "ja", K_WARNUNG: "schlecht"},
    "Versorgungslücke,\nKälte bekannt": {K_LUECKE: "ja", K_KAELTE: "ja"},
    "Versorgungsverlust gering": {K_VERSORGUNG: "gering"},
}
VW_SPALTEN = {"P_versorgungsluecke": (K_LUECKE, "ja"), "P_laeden_ueberlastet_hoch": (K_LAEDEN, "hoch"),
              "P_not_zuhause_hoch": (K_NOT, "hoch"), "P_versorgungsverlust_hoch": (K_VERSORGUNG, "hoch")}


def abfragen(netz):
    """Alle Vorwärts- und Diagnose-Abfragen eines Netzes als zwei flache Dictionaries."""
    inf = VariableElimination(netz)
    vw = {(n, sp): p_zustand(inf, k, w, ev) for n, ev in VORWAERTS_SZENARIEN.items()
          for sp, (k, w) in VW_SPALTEN.items()}
    dg = {(n, f"P_{k}_{w}"): (np.nan if k in ev else p_zustand(inf, k, w, ev))
          for n, ev in FAELLE.items() for k, w in ZIEL.items()}
    return vw, dg


def pruef_aufgaben(rng):
    """Neue ABM-Läufe je benanntem Szenario (für die direkte Prüfung der Vorwärts-Tabelle).
    θ wie im Netz: gleichverteilt über den Versuchsplan bzw. aus der Stufe 'hoch'."""
    aufgaben, nr = [], 900_000
    for name, ev in VORWAERTS_SZENARIEN.items():
        schalter = tuple(ZUSTAENDE[k].index(ev[k]) for k in SCHALTER)
        lo, hi = (THETA_GRENZEN[1], THETA_MAX) if ev.get(K_SOZIAL) == "hoch" else (THETA_MIN, THETA_MAX)
        for th in rng.uniform(lo, hi, PRUEF_LAEUFE):
            aufgaben.append((nr, schalter, round(float(th), 3), nr))
            nr += 1
    return aufgaben


# =====================================================================================
# C/D) Hauptprogramm
# =====================================================================================
def main():
    rng = np.random.default_rng(10)
    aufgaben = ziehe_szenarien(LAEUFE, rng)
    pruef = pruef_aufgaben(np.random.default_rng(11))
    print(f"A) {LAEUFE} ABM-Läufe mit zufälligen Szenarien + {len(pruef)} Prüfläufe "
          f"({PROZESSE} Prozesse) ...")
    # "fork": die Kindprozesse erben die geladenen Daten, das Skript läuft nicht erneut
    with mp.get_context("fork").Pool(PROZESSE) as pool:
        roh = pd.DataFrame(pool.map(ein_lauf, aufgaben, chunksize=4))
        roh_pruef = pd.DataFrame(pool.map(ein_lauf, pruef, chunksize=4))
    t_sim = time.time() - START
    print(f"   fertig nach {t_sim:.0f} s; Versorgungslücke (≥ {LUECKE_SCHWELLE:.0%} der Bevölkerung "
          f"≥ 12 h ohne Essen/Wasser) in {np.mean(roh.luecke_lang >= LUECKE_SCHWELLE):.0%} der Läufe; "
          f"Anlaufstelle gekippt (nur Info) in {roh.gekippt.mean():.0%}")

    # ---------------------------------------------------------------------------------
    # A2) Direkte Effekte im ABM (zufällig gezogene Schalter -> kausaler Effekt)
    # ---------------------------------------------------------------------------------
    effekte = []
    groessen = {"luecke_lang": "Anteil Bevölkerung mit Lücke ≥ 12 h",
                "not_zuhause": "Not zuhause (Anteil Haushalte)",
                "spitze_anlaufstelle": "Spitzen-Nachfrage Anlaufstelle (× Kapazität)",
                "versorgungsverlust_h": "Versorgungsverlust (h)"}
    brng = np.random.default_rng(12)
    for k in SCHALTER:
        an = roh[k] == ZUSTAENDE[k][1]
        for gr, text in groessen.items():
            x, y = roh.loc[an, gr].astype(float).to_numpy(), roh.loc[~an, gr].astype(float).to_numpy()
            boot = [brng.choice(x, len(x)).mean() - brng.choice(y, len(y)).mean() for _ in range(1000)]
            lo, hi = intervall(boot)
            effekte.append({"schalter": k, "alternative": ZUSTAENDE[k][1], "groesse": text,
                            "mittel_standard": y.mean(), "mittel_alternative": x.mean(),
                            "effekt_abm": x.mean() - y.mean(), "effekt_lo90": lo, "effekt_hi90": hi})

    # ---------------------------------------------------------------------------------
    # B) Kreuzvalidierung: alles Lernen in jeder Falte neu
    # ---------------------------------------------------------------------------------
    print(f"B) {FALTEN}-fache Kreuzvalidierung (Grenzen, Struktur-Bootstrap mit "
          f"{KANTEN_BOOTSTRAP_FALTE} Wiederholungen und Tabellen je Falte neu) ...")
    falte = np.random.default_rng(13).permutation(np.arange(LAEUFE) % FALTEN)
    vw_alle, rw_alle, kanten_falten = [], [], []
    for f in range(FALTEN):
        L, T = roh[falte != f], roh[falte == f]
        g = grenzen_bestimmen(L)
        lern, test = diskretisieren(L, g), diskretisieren(T, g)
        lern["lauf"], test["lauf"] = L.lauf.to_numpy(), T.lauf.to_numpy()
        stabil, _ = kanten_bootstrap(lern.drop(columns="lauf"), KANTEN_BOOTSTRAP_FALTE,
                                     np.random.default_rng(100 + f))
        kanten_falten.append(stabil)
        lern_ohne = lern.drop(columns="lauf")
        netze = {"netz": lerne_netz(lern_ohne, KANTEN_PFLICHT + stabil),
                 "hand": lerne_netz(lern_ohne)}
        for e in ESS_PRUEFEN:
            if e != ESS:
                netze[f"ess{e}"] = lerne_netz(lern_ohne, KANTEN_PFLICHT + stabil, ess=e)
        vw, rw = vorhersagen(lern_ohne, test, netze)
        vw["falte"], rw["falte"] = f, f
        vw_alle.append(vw)
        rw_alle.append(rw)
        print(f"   Falte {f + 1}: {sum(k not in KANTEN for k in stabil)} neue Kanten, "
              f"{sum(k not in stabil for k in KANTEN_VORSCHLAG)} Vorschläge von Hand entfernt")
    vw = pd.concat(vw_alle, ignore_index=True)
    rw = pd.concat(rw_alle, ignore_index=True)

    # Gütemaße mit Bootstrap-Intervallen (über die Läufe, gepaart für alle Modelle)
    modelle = ["netz", "hand", "tabelle", "grundrate"] + [f"ess{e}" for e in ESS_PRUEFEN if e != ESS]
    namen_m = {"netz": f"Netz ergänzt (ESS {ESS})", "hand": "Netz von Hand", "tabelle": "Tabelle direkt",
               "grundrate": "Grundrate", **{f"ess{e}": f"Netz ergänzt (ESS {e})" for e in ESS_PRUEFEN}}
    y = vw.eingetreten.to_numpy()
    P = {m: vw[f"p_{m}"].to_numpy() for m in modelle}
    grb = np.random.default_rng(14)
    idx = [grb.integers(0, len(y), len(y)) for _ in range(GUETE_BOOTSTRAP)]

    def bss(p, yy, pg):
        return 1 - brier(p, yy) / max(brier(pg, yy), 1e-12)

    kal = []
    for m in modelle:
        steig, citl = kalibrierungs_steigung(P[m], y)
        b_bss = [bss(P[m][i], y[i], P["grundrate"][i]) for i in idx]
        b_log = [log_score(P[m][i], y[i]) for i in idx]
        b_auc = [auc(P[m][i], y[i]) for i in idx[:300]]
        kal.append({"teil": "vorwaerts", "was": "Versorgungslücke", "modell": namen_m[m], "kurz": m,
                    "n": len(y), "brier": brier(P[m], y),
                    "brier_skill": bss(P[m], y, P["grundrate"]),
                    "bss_lo90": intervall(b_bss)[0], "bss_hi90": intervall(b_bss)[1],
                    "log_score": log_score(P[m], y),
                    "log_lo90": intervall(b_log)[0], "log_hi90": intervall(b_log)[1],
                    "auc": auc(P[m], y), "auc_lo90": intervall(b_auc)[0], "auc_hi90": intervall(b_auc)[1],
                    "kal_steigung": steig, "kal_mittel_abweichung": citl})
    diff = [bss(P["netz"][i], y[i], P["grundrate"][i]) - bss(P["tabelle"][i], y[i], P["grundrate"][i])
            for i in idx]
    diff_log = [log_score(P["netz"][i], y[i]) - log_score(P["tabelle"][i], y[i]) for i in idx]
    kal.append({"teil": "vergleich", "was": "BSS Netz ergänzt − Tabelle direkt (gepaart)",
                "brier_skill": bss(P["netz"], y, P["grundrate"]) - bss(P["tabelle"], y, P["grundrate"]),
                "bss_lo90": intervall(diff)[0], "bss_hi90": intervall(diff)[1],
                "log_score": log_score(P["netz"], y) - log_score(P["tabelle"], y),
                "log_lo90": intervall(diff_log)[0], "log_hi90": intervall(diff_log)[1]})
    # Diagnose: je Ursache und Variante, Bootstrap über die Läufe
    for (variante, k), gr in rw.groupby(["variante", "ursache"], sort=False):
        yy, pn, pp = gr.eingetreten.to_numpy(), gr.p_netz.to_numpy(), gr.p_prior.to_numpy()
        ib = [grb.integers(0, len(yy), len(yy)) for _ in range(GUETE_BOOTSTRAP // 2)]
        b_bss = [bss(pn[i], yy[i], pp[i]) for i in ib]
        b_auc = [auc(pn[i], yy[i]) for i in ib[:300]]
        kal.append({"teil": f"diagnose_{variante}", "was": ZIEL_LESBAR[k], "modell": "Netz ergänzt",
                    "kurz": k, "n": len(yy), "brier": brier(pn, yy), "brier_grundrate": brier(pp, yy),
                    "brier_skill": bss(pn, yy, pp), "bss_lo90": intervall(b_bss)[0],
                    "bss_hi90": intervall(b_bss)[1], "log_score": log_score(pn, yy),
                    "auc": auc(pn, yy), "auc_lo90": intervall(b_auc)[0], "auc_hi90": intervall(b_auc)[1],
                    "kal_steigung": kalibrierungs_steigung(pn, yy)[0]})
    kal = pd.DataFrame(kal)
    kal.to_csv(ERG / f"bayes_netz_kalibrierung{ENDUNG}.csv", index=False, float_format="%.4f")
    print(kal[["teil", "was", "modell", "brier_skill", "bss_lo90", "bss_hi90", "log_score", "auc",
               "kal_steigung"]].round(3).to_string(index=False))

    # ---------------------------------------------------------------------------------
    # C) Endnetz aus ALLEN Läufen (Leistung wurde oben per Kreuzvalidierung geschätzt)
    # ---------------------------------------------------------------------------------
    print(f"C) Endnetz: Struktur-Bootstrap mit {KANTEN_BOOTSTRAP} Wiederholungen auf allen Läufen ...")
    g = grenzen_bestimmen(roh)
    daten = diskretisieren(roh, g)
    pd.concat([roh, daten.add_prefix("knoten_"), pd.Series(falte, name="falte")], axis=1).to_csv(
        ERG / f"bayes_netz_faelle{ENDUNG}.csv", index=False, float_format="%.4f")
    print(f"   Stufen: Warnung gut ab {g['warnung']:.1%} verstanden; Not zuhause keine ≤ {NOT_NULL:.1%}, "
          f"hoch > {g['not'][1]:.3f}; Läden {g['laeden'][0]:.0f}/{g['laeden'][1]:.0f} h; "
          f"Versorgungsverlust {g['verlust'][0]:.1f}/{g['verlust'][1]:.1f} h")
    print("   Fälle je Stufe 'Not zuhause' (nach Vorsorge):")
    print(pd.crosstab(daten[K_VORSORGE], daten[K_NOT]).to_string())
    stabil, haeufigkeit = kanten_bootstrap(daten, KANTEN_BOOTSTRAP, np.random.default_rng(20))
    alle_k = KANTEN_PFLICHT + KANTEN_VORSCHLAG + KANDIDATEN
    in_falten = {k: sum(k in kf for kf in kanten_falten) for k in alle_k}
    kanten_tab = pd.DataFrame({"von": [a for a, b in alle_k], "nach": [b for a, b in alle_k],
                               "art": ["Pflicht (von Hand)"] * len(KANTEN_PFLICHT)
                               + ["Vorschlag (von Hand)"] * len(KANTEN_VORSCHLAG)
                               + ["neu (Kandidat)"] * len(KANDIDATEN),
                               "bootstrap_haeufigkeit": [1.0 if k in KANTEN_PFLICHT else haeufigkeit[k]
                                                         for k in alle_k],
                               "in_falten_gewaehlt": [FALTEN if k in KANTEN_PFLICHT else in_falten[k]
                                                      for k in alle_k],
                               "im_endnetz": [k in KANTEN_PFLICHT or k in stabil for k in alle_k]})
    kanten_tab = kanten_tab.sort_values("bootstrap_haeufigkeit", ascending=False)
    kanten_tab.to_csv(ERG / f"bayes_netz_kanten{ENDUNG}.csv", index=False, float_format="%.3f")
    neu = [k for k in stabil if k not in KANTEN]
    entfernt = [k for k in KANTEN_VORSCHLAG if k not in stabil]
    print(f"   neue Kanten (≥ {KANTEN_SCHWELLE:.0%}): "
          + ("; ".join(f"{a} -> {b} ({haeufigkeit[(a, b)]:.0%})" for a, b in neu) or "keine"))
    print("   entfernte Vorschläge von Hand: "
          + ("; ".join(f"{a} -> {b} ({haeufigkeit[(a, b)]:.0%})" for a, b in entfernt) or "keine"))
    netz = lerne_netz(daten, KANTEN_PFLICHT + stabil)
    assert netz.check_model()

    # B2) Unabhängigkeitstests: jede Kante von Hand (hängt das Kind wirklich vom Elternteil
    #     ab, gegeben die übrigen Eltern?) und jede fehlende Kandidatenkante (ist das Kind
    #     unabhängig, gegeben seine Eltern im Endnetz?)
    tests = []
    eltern = {k: list(netz.get_parents(k)) for k in ZUSTAENDE}
    for a, b in netz.edges():
        G, df, p, cmi = g_test(daten, a, b, [e for e in eltern[b] if e != a])
        tests.append({"art": "Kante im Netz" + (" (neu)" if (a, b) not in KANTEN else " (von Hand)"),
                      "von": a, "nach": b, "G": G, "df": df, "p": p, "cmi_nats": cmi})
    for a, b in KANTEN_VORSCHLAG + KANDIDATEN:
        if (a, b) in stabil:
            continue
        G, df, p, cmi = g_test(daten, a, b, eltern[b])
        tests.append({"art": "fehlende Kante", "von": a, "nach": b, "G": G, "df": df, "p": p,
                      "cmi_nats": cmi})
    tests = pd.DataFrame(tests)
    # Holm-Korrektur innerhalb jeder Art (viele Tests gleichzeitig)
    for art, gr in tests.groupby("art"):
        ordnung = gr.p.fillna(1).sort_values().index
        m = len(ordnung)
        holm = np.maximum.accumulate([(m - i) * tests.loc[j, "p"] for i, j in enumerate(ordnung)])
        tests.loc[ordnung, "p_holm"] = np.minimum(holm, 1)
    tests.to_csv(ERG / f"bayes_netz_unabhaengigkeit{ENDUNG}.csv", index=False, float_format="%.4g")
    schwach = tests[(tests.art.str.startswith("Kante")) & (tests.cmi_nats < 0.005)]
    fehlend = tests[(tests.art == "fehlende Kante") & (tests.p_holm < 0.01) & (tests.cmi_nats >= 0.005)]
    print(f"   G-Tests: {len(schwach)} Kanten im Netz mit kaum Wirkung (CMI < 0,005 nats); "
          f"{len(fehlend)} fehlende Kanten mit deutlicher Abhängigkeit (Holm p < 0,01, CMI ≥ 0,005)")
    if len(fehlend):
        print(fehlend.sort_values("cmi_nats", ascending=False).head(8)[["von", "nach", "cmi_nats", "p_holm"]]
              .to_string(index=False))

    # Fallzahl je Tabellenzeile (CPT) – wie dünn sind die Tabellen?
    zellen = []
    for k in ZUSTAENDE:
        el = eltern[k]
        if not el:
            continue
        n_komb = int(np.prod([len(ZUSTAENDE[e]) for e in el]))
        n_je = daten.groupby(el).size()
        alle = n_je.reindex(pd.MultiIndex.from_product([ZUSTAENDE[e] for e in el]) if len(el) > 1
                            else ZUSTAENDE[el[0]], fill_value=0)
        zellen.append({"knoten": k, "eltern": ", ".join(el), "zeilen": n_komb,
                       "leer": int((alle == 0).sum()), "unter_5": int((alle < 5).sum()),
                       "median_faelle": float(np.median(alle)), "min_faelle": int(alle.min())})
    zellen = pd.DataFrame(zellen)
    zellen.to_csv(ERG / f"bayes_netz_zellen{ENDUNG}.csv", index=False)
    print(f"   Tabellenzeilen: {zellen.zeilen.sum()} insgesamt, {zellen.leer.sum()} leer "
          f"(meist Kombinationen, die das ABM nicht erzeugt), {zellen.unter_5.sum()} mit < 5 Fällen")

    # ---------------------------------------------------------------------------------
    # C1/C2) Abfragen vorwärts und rückwärts, mit Spannen aus einem Bootstrap der Tabellen
    # ---------------------------------------------------------------------------------
    print(f"D) Abfragen mit Parameter-Bootstrap ({PARAM_BOOTSTRAP} Wiederholungen) ...")
    vw_p, dg_p = abfragen(netz)
    prng = np.random.default_rng(21)
    vw_b, dg_b = [], []
    for _ in range(PARAM_BOOTSTRAP):
        nb = lerne_netz(daten.iloc[prng.integers(0, len(daten), len(daten))].reset_index(drop=True),
                        KANTEN_PFLICHT + stabil)
        a, b = abfragen(nb)
        vw_b.append(a)
        dg_b.append(b)
    vorwaerts = []
    for name in VORWAERTS_SZENARIEN:
        z = {"szenario": name}
        for sp in VW_SPALTEN:
            lo, hi = intervall([b[(name, sp)] for b in vw_b])
            z[sp], z[f"{sp}_lo90"], z[f"{sp}_hi90"] = vw_p[(name, sp)], lo, hi
        vorwaerts.append(z)
    vorwaerts = pd.DataFrame(vorwaerts)
    diagnose = []
    for name in FAELLE:
        z = {"beobachtung": name.replace("\n", " ")}
        for k, w in ZIEL.items():
            sp = f"P_{k}_{w}"
            lo, hi = intervall([b[(name, sp)] for b in dg_b])
            z[sp], z[f"{sp}_lo90"], z[f"{sp}_hi90"] = dg_p[(name, sp)], lo, hi
        diagnose.append(z)
    diagnose = pd.DataFrame(diagnose)
    diagnose.to_csv(ERG / f"bayes_netz_diagnose{ENDUNG}.csv", index=False, float_format="%.3f")

    # Direkte Prüfung der Vorwärts-Tabelle gegen neue ABM-Läufe
    pruef_d = diskretisieren(roh_pruef, g)
    abm_pruef = []
    for j, name in enumerate(VORWAERTS_SZENARIEN):
        teil = slice(j * PRUEF_LAEUFE, (j + 1) * PRUEF_LAEUFE)
        for sp, (k, w) in VW_SPALTEN.items():
            treffer = int((pruef_d[k].iloc[teil] == w).sum())
            lo, hi = wilson(treffer, PRUEF_LAEUFE)
            abm_pruef.append({"szenario": name, "groesse": sp, "netz": vw_p[(name, sp)],
                              "netz_lo90": vorwaerts.loc[j, f"{sp}_lo90"],
                              "netz_hi90": vorwaerts.loc[j, f"{sp}_hi90"],
                              "abm_anteil": treffer / PRUEF_LAEUFE, "abm_lo90": lo, "abm_hi90": hi,
                              "abm_laeufe": PRUEF_LAEUFE})
    abm_pruef = pd.DataFrame(abm_pruef)
    abm_pruef["netz_im_abm_intervall"] = (abm_pruef.netz >= abm_pruef.abm_lo90) & \
                                         (abm_pruef.netz <= abm_pruef.abm_hi90)
    abm_pruef.to_csv(ERG / f"bayes_netz_abm_pruefung{ENDUNG}.csv", index=False, float_format="%.3f")
    for sp in VW_SPALTEN:
        vorwaerts[f"{sp}_abm"] = abm_pruef.loc[abm_pruef.groesse == sp, "abm_anteil"].to_numpy()
    vorwaerts.to_csv(ERG / f"bayes_netz_vorwaerts{ENDUNG}.csv", index=False, float_format="%.3f")
    print(vorwaerts[["szenario", "P_versorgungsluecke", "P_versorgungsluecke_lo90",
                     "P_versorgungsluecke_hi90", "P_versorgungsluecke_abm"]].round(2).to_string(index=False))
    print(f"   Netz-Vorhersage im 90-%-Intervall der neuen ABM-Läufe: "
          f"{abm_pruef.netz_im_abm_intervall.sum()} von {len(abm_pruef)} Werten; "
          f"mittlere absolute Abweichung {np.mean(np.abs(abm_pruef.netz - abm_pruef.abm_anteil)):.3f}")

    # Direkte Effekte: ABM gegen Netz (Effekt des Schalters, übrige Ursachen gemittelt)
    inf = VariableElimination(netz)
    netz_eff = {}
    for k in SCHALTER:
        for gr, (knoten, zust) in {"luecke_lang": (K_LUECKE, "ja"), "not_zuhause": (K_NOT, "hoch")}.items():
            netz_eff[(k, gr)] = (p_zustand(inf, knoten, zust, {k: ZUSTAENDE[k][1]})
                                 - p_zustand(inf, knoten, zust, {k: ZUSTAENDE[k][0]}))
    effekte = pd.DataFrame(effekte)
    effekte["effekt_netz"] = [netz_eff.get((k, gr)) for k, gr in
                              zip(effekte.schalter, ["luecke_lang", "not_zuhause", "spitze_anlaufstelle",
                                                     "versorgungsverlust_h"] * len(SCHALTER))]
    effekte.loc[effekte.groesse.str.startswith("Not"), "hinweis_netz"] = "Netz: Änderung P(Not hoch), nicht Mittelwert"
    effekte.loc[effekte.groesse.str.startswith("Anteil"), "hinweis_netz"] = "Netz: Änderung P(Versorgungslücke = ja)"
    effekte.to_csv(ERG / f"bayes_netz_direkte_effekte{ENDUNG}.csv", index=False, float_format="%.4f")
    print("   Direkte Effekte im ABM (Alternative − Standard, 90-%-Intervall):")
    print(effekte[["schalter", "groesse", "effekt_abm", "effekt_lo90", "effekt_hi90", "effekt_netz"]]
          .round(3).to_string(index=False))

    # =================================================================================
    # Grafiken
    # =================================================================================
    zeichne_struktur(netz, neu, entfernt, haeufigkeit)
    zeichne_inferenz(vorwaerts, diagnose)
    zeichne_kalibrierung(vw, kal, abm_pruef)
    print(f"Fertig in {time.time() - START:.0f} s (davon Simulation {t_sim:.0f} s). "
          f"Grafiken: ergebnisse/bayes_netz_*{ENDUNG}.png")


# -------------------------------------------------------------------------------------
# Grafik 1: Struktur des Netzes
# -------------------------------------------------------------------------------------
SCHICHT_FARBE = ["#cfe2f3", "#d9ead3", "#fff2cc", "#f4cccc", "#d9d2e9"]
SCHICHT_NAME = ["1 Szenario / Ursache", "2 Lage zuhause (Warnung, Vorräte)", "3 Nachfrage",
                "4 Engpässe", "5 Leistung"]
LESBAR = {K_NETZ: "Mobilfunk\ngestuft / robust", K_NOTSTROM: "Notstrom Läden\nwenig / voll",
          K_WASSER: "Leitungswasser\nfällt aus / bleibt", K_VORSORGE: "Vorsorge\nwie befragt / BBK",
          K_KAELTE: "Kältewelle\nnein / ja", K_SOZIAL: "soziale Ansteckung\nniedrig / mittel / hoch",
          K_WARNUNG: "Warnung verstanden\ngut / schlecht",
          K_NOT: "Not zuhause\nkeine / mittel / hoch",
          K_LUECKE: f"Versorgungslücke\n≥ {LUECKE_SCHWELLE:.0%} ≥ 12 h ohne\nEssen/Wasser: ja / nein",
          K_LAEDEN: "Läden überlastet\ngering / mittel / hoch",
          K_VERSORGUNG: "Versorgungsverlust\ngering / mittel / hoch"}
for s in SERVICES:
    LESBAR[K_NACHFRAGE[s]] = f"Nachfrage\n{s}"


def positionen():
    """Feste Anordnung in Schichten von oben (Ursache) nach unten (Wirkung)."""
    pos = {k: (1.2 + i * 2.05, 6.2) for i, k in enumerate(URSACHEN)}
    pos[K_WARNUNG] = (2.2, 4.8)
    pos[K_NOT] = (7.4, 4.8)
    for i, s in enumerate(SERVICES):
        pos[K_NACHFRAGE[s]] = (1.8 + i * 2.6, 3.4)
    pos[K_LAEDEN] = (6.4, 2.0)
    pos[K_LUECKE] = (9.0, 0.6)
    pos[K_VERSORGUNG] = (3.8, 0.6)
    return pos


def schicht(k):
    for i, sch in enumerate(SCHICHTEN):
        if k in sch:
            return i
    return 4


def zeichne_struktur(netz, neue_kanten, entfernt, haeufigkeit):
    pos = positionen()
    fig, ax = plt.subplots(figsize=(15, 9))
    for a, b in entfernt:                                   # entfernte Vorschläge: blass gepunktet
        (x1, y1), (x2, y2) = pos[a], pos[b]
        ax.add_patch(FancyArrowPatch((x1, y1 - 0.3), (x2, y2 + 0.3), arrowstyle="-|>",
                                     mutation_scale=8, color="lightgrey", lw=0.8, ls=":",
                                     connectionstyle="arc3,rad=0.04"))
    for a, b in netz.edges():
        (x1, y1), (x2, y2) = pos[a], pos[b]
        neu = (a, b) in neue_kanten
        ax.add_patch(FancyArrowPatch((x1, y1 - 0.3), (x2, y2 + 0.3), arrowstyle="-|>",
                                     mutation_scale=11, color="tab:red" if neu else "grey",
                                     lw=1.4 if neu else 0.8, alpha=0.9 if neu else 0.6,
                                     ls="--" if neu else "-", connectionstyle="arc3,rad=0.04"))
        if neu:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{haeufigkeit[(a, b)]:.0%}", color="tab:red",
                    fontsize=8, ha="center", bbox=dict(fc="white", ec="none", pad=0.5))
    ax.plot([], [], c="grey", label="von Hand (Mechanismus in abm.py), von den Daten gestützt")
    ax.plot([], [], c="lightgrey", ls=":", label="von Hand vorgeschlagen, von der Strukturprüfung entfernt")
    ax.plot([], [], c="tab:red", ls="--",
            label=f"ergänzt: BIC-Suche, in ≥ {KANTEN_SCHWELLE:.0%} von {KANTEN_BOOTSTRAP} Bootstrap-Wiederholungen")
    ax.legend(loc="lower right", fontsize=9)
    for k, (x, y) in pos.items():
        ax.add_patch(FancyBboxPatch((x - 0.92, y - 0.3), 1.84, 0.6, boxstyle="round,pad=0.03",
                                    fc=SCHICHT_FARBE[schicht(k)], ec="k", lw=0.8, zorder=3))
        ax.text(x, y, LESBAR[k], ha="center", va="center", fontsize=8.3, zorder=4)
    for i, (name, f) in enumerate(zip(SCHICHT_NAME, SCHICHT_FARBE)):
        ax.add_patch(FancyBboxPatch((12.6, 4.6 - i * 0.5), 0.3, 0.3, boxstyle="round,pad=0.02",
                                    fc=f, ec="k", lw=0.6))
        ax.text(13.0, 4.75 - i * 0.5, name, va="center", fontsize=9)
    ax.set_xlim(0, 15.6)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    ax.set_title("Kleines Bayes'sches Netz: Szenario → Lage zuhause → Nachfrage → Engpässe → "
                 f"Versorgung\n(höchstens {MAX_ELTERN} Eltern je Knoten; Tabellen aus ABM-Läufen, "
                 f"Dirichlet-Prior ESS = {ESS}; Zielgröße: Versorgungslücke)",
                 fontsize=11.5)
    fig.text(0.5, 0.01, HINWEIS, ha="center", fontsize=9, color="grey")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(ERG / f"bayes_netz_struktur{ENDUNG}.png", dpi=130)
    plt.close(fig)


# -------------------------------------------------------------------------------------
# Grafik 2: Inferenz vorwärts und rückwärts
# -------------------------------------------------------------------------------------
def zeichne_inferenz(vorwaerts, diagnose):
    fig, axs = plt.subplots(1, 2, figsize=(20, 8), gridspec_kw={"width_ratios": [1.05, 1.6]})
    ax = axs[0]
    spalten = list(VW_SPALTEN)
    mat = vorwaerts[spalten].to_numpy() * 100
    bild = ax.imshow(mat, cmap="Reds", vmin=0, vmax=100, aspect="auto")
    for i in range(mat.shape[0]):
        for j, sp in enumerate(spalten):
            lo, hi = vorwaerts.loc[i, f"{sp}_lo90"] * 100, vorwaerts.loc[i, f"{sp}_hi90"] * 100
            abm_w = vorwaerts.loc[i, f"{sp}_abm"] * 100
            ax.text(j, i, f"{mat[i, j]:.0f}\n({lo:.0f}–{hi:.0f})\nABM {abm_w:.0f}", ha="center",
                    va="center", fontsize=7.2, color="white" if mat[i, j] > 60 else "k")
    ax.set_yticks(range(len(vorwaerts)), vorwaerts.szenario, fontsize=9)
    ax.set_xticks(range(len(spalten)), ["Versorgungs-\nlücke", "Läden stark\nüberlastet",
                                        "Not zuhause\nhoch", "Versorgungs-\nverlust hoch"], fontsize=8.5)
    ax.set_title("Vorwärts (Prognose): Netz in % (90-%-Spanne aus Tabellen-Bootstrap)\n"
                 f"und Anteil in {PRUEF_LAEUFE} neuen ABM-Läufen; nicht genannte Schalter wie R0",
                 fontsize=10)
    fig.colorbar(bild, ax=ax, fraction=0.04, label="%")

    ax = axs[1]
    namen = list(FAELLE)
    n_u = len(ZIEL)
    breite = 0.8 / n_u
    farben = ["tab:blue", "tab:orange", "tab:cyan", "tab:green", "tab:purple", "tab:red"]
    for j, (k, w) in enumerate(ZIEL.items()):
        sp = f"P_{k}_{w}"
        werte = diagnose[sp].to_numpy() * 100
        lo = diagnose[f"{sp}_lo90"].to_numpy() * 100
        hi = diagnose[f"{sp}_hi90"].to_numpy() * 100
        x = np.arange(len(namen)) + (j - (n_u - 1) / 2) * breite
        ax.bar(x, np.nan_to_num(werte), breite, color=farben[j], label=ZIEL_LESBAR[k])
        ok = ~np.isnan(werte)
        ax.errorbar(x[ok], werte[ok], yerr=[werte[ok] - lo[ok], hi[ok] - werte[ok]], fmt="none",
                    ecolor="k", lw=0.7, capsize=1.5)
        for xi, wi, hii in zip(x, werte, hi):
            ax.text(xi, (0 if np.isnan(wi) else hii) + 1.2, "bek." if np.isnan(wi) else f"{wi:.0f}",
                    ha="center", fontsize=6.3)
    ax.set_xticks(range(len(namen)), namen, fontsize=8, rotation=20, ha="right")
    ax.set_ylim(0, 115)
    ax.set_ylabel("P(Ursache | Beobachtung) in %")
    ax.set_title("Rückwärts (Diagnose): Was ist wahrscheinlich die Ursache?\n"
                 "Striche = 90-%-Spanne · „bek.“ = als bekannt gesetzt · Prior = Versuchsplan (50 %)",
                 fontsize=10)
    ax.legend(fontsize=8, loc="upper center", ncol=n_u)
    fig.suptitle("Bayes'sches Netz: Schlüsse in beide Richtungen", fontsize=13)
    fig.text(0.5, 0.01, HINWEIS, ha="center", fontsize=9, color="grey")
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(ERG / f"bayes_netz_inferenz{ENDUNG}.png", dpi=130)
    plt.close(fig)


# -------------------------------------------------------------------------------------
# Grafik 3: Prüfung
# -------------------------------------------------------------------------------------
def zuverlaessigkeit(ax, p, y, label, farbe, bins=8):
    """Reliability-Diagramm: vorhergesagte Wahrscheinlichkeit (in Gruppen) gegen die
    beobachtete Häufigkeit, mit 90-%-Wilson-Intervall. Auf der Diagonale = gut kalibriert."""
    p, y = np.asarray(p), np.asarray(y, float)
    kanten = np.linspace(0, 1, bins + 1)
    gruppe = np.clip(np.digitize(p, kanten) - 1, 0, bins - 1)
    for g in range(bins):
        m = gruppe == g
        if m.sum() >= 5:
            lo, hi = wilson(y[m].sum(), m.sum())
            ax.plot([p[m].mean()] * 2, [lo, hi], c=farbe, lw=1, alpha=0.6)
    xs = [p[gruppe == g].mean() for g in range(bins) if (gruppe == g).sum() >= 5]
    ys = [y[gruppe == g].mean() for g in range(bins) if (gruppe == g).sum() >= 5]
    ax.plot(xs, ys, marker="o", c=farbe, label=label)


def zeichne_kalibrierung(vw, kal, abm_pruef):
    fig, axs = plt.subplots(1, 4, figsize=(24, 5.8), gridspec_kw={"width_ratios": [1, 1, 1.4, 1]})
    ax = axs[0]
    ax.plot([0, 1], [0, 1], "k--", lw=0.8)
    zuverlaessigkeit(ax, vw.p_netz, vw.eingetreten, "Netz ergänzt", "tab:red")
    zuverlaessigkeit(ax, vw.p_hand, vw.eingetreten, "Netz von Hand", "tab:orange")
    zuverlaessigkeit(ax, vw.p_tabelle, vw.eingetreten, "Tabelle direkt", "grey")
    st = kal.set_index("kurz").loc[["netz", "hand", "tabelle"], "kal_steigung"]
    ax.set(xlabel="vorhergesagt P(Versorgungslücke)", ylabel="beobachtete Häufigkeit",
           title=f"Vorwärts: Kalibrierung ({FALTEN}-fache Kreuzvalidierung)\n"
                 f"Steigung Netz {st['netz']:.2f} · von Hand {st['hand']:.2f} · Tabelle {st['tabelle']:.2f}"
                 " (1 = ideal)")
    ax.legend(fontsize=8, loc="upper left")

    ax = axs[1]
    v = kal[kal.teil == "vorwaerts"].reset_index(drop=True)
    farben = {"netz": "tab:red", "hand": "tab:orange", "tabelle": "grey", "grundrate": "lightgrey"}
    v["farbe"] = [farben.get(k, "mistyrose") for k in v.kurz]
    x = np.arange(len(v))
    ax.bar(x, v.brier_skill, color=v.farbe)
    ax.errorbar(x, v.brier_skill, yerr=[v.brier_skill - v.bss_lo90, v.bss_hi90 - v.brier_skill],
                fmt="none", ecolor="k", capsize=3, lw=0.8)
    for i, r in v.iterrows():
        ax.text(i, max(r.brier_skill, 0) + 0.12, f"{r.brier_skill:.2f}\nLog {r.log_score:.3f}"
                + ("" if np.isnan(r.auc) else f"\nAUC {r.auc:.2f}"), ha="center", fontsize=7)
    ax.set_xticks(x, [m.replace(" (", "\n(").replace("Tabelle direkt", "Tabelle\ndirekt") for m in v.modell],
                  fontsize=7.5, rotation=35, ha="right")
    ax.axhline(0, c="k", lw=0.6)
    ax.set_ylim(min(-0.1, v.bss_lo90.min() - 0.05), 1.3)
    d = kal[kal.teil == "vergleich"].iloc[0]
    ax.set_title("Vorwärts: Brier Skill Score mit 90-%-Intervall\n"
                 f"Netz − Tabelle: {d.brier_skill:+.3f} [{d.bss_lo90:+.3f}; {d.bss_hi90:+.3f}]",
                 fontsize=10)

    ax = axs[2]
    for j, (variante, farbe, text) in enumerate((("mit_not", "tab:blue", "aus Lücke, Läden, Not zuhause, Versorgungsverlust, Warnung"),
                                                 ("ohne_not", "tab:cyan", "ohne „Not zuhause“"))):
        d = kal[kal.teil == f"diagnose_{variante}"].reset_index(drop=True)
        x = np.arange(len(d)) + (j - 0.5) * 0.38
        ax.bar(x, d.brier_skill, 0.38, color=farbe, label=text)
        ax.errorbar(x, d.brier_skill, yerr=[d.brier_skill - d.bss_lo90, d.bss_hi90 - d.brier_skill],
                    fmt="none", ecolor="k", capsize=2, lw=0.7)
        for xi, r in zip(x, d.itertuples()):
            ax.text(xi, max(r.bss_hi90, 0) + 0.03, f"{r.brier_skill:.2f}\nAUC\n{r.auc:.2f}",
                    ha="center", fontsize=6.3)
        namen = d.was
    ax.set_xticks(np.arange(len(namen)), [w.replace(" ", "\n", 1) for w in namen], fontsize=8)
    ax.axhline(0, c="k", lw=0.8)
    ax.set_ylim(-0.35, 1.45)
    ax.set_ylabel("Brier Skill Score (0 = Prior, < 0 = schlechter als Prior)")
    ax.set_title("Rückwärts: Ursachen aus beobachteten Folgen erschließen\n"
                 "(Intervall schneidet 0 → aus den Folgen nicht erkennbar)", fontsize=10)
    ax.legend(fontsize=8, loc="upper right")

    ax = axs[3]
    a = abm_pruef[abm_pruef.groesse == "P_versorgungsluecke"].reset_index(drop=True)
    yy = np.arange(len(a))[::-1]
    ax.errorbar(a.abm_anteil, yy, xerr=[a.abm_anteil - a.abm_lo90, a.abm_hi90 - a.abm_anteil], fmt="o",
                c="k", capsize=3, label=f"neue ABM-Läufe (je {PRUEF_LAEUFE}, Wilson 90 %)")
    ax.errorbar(a.netz, yy + 0.2, xerr=[a.netz - a.netz_lo90, a.netz_hi90 - a.netz], fmt="s",
                c="tab:red", capsize=3, label="Bayes-Netz (Tabellen-Bootstrap 90 %)")
    ax.set_yticks(yy, a.szenario, fontsize=8)
    ax.set_xlim(-0.03, 1.03)
    ax.set(xlabel="P(Versorgungslücke)")
    ax.set_title("Direkte Prüfung der Vorwärts-Tabelle\ngegen neue ABM-Läufe", fontsize=10)
    ax.legend(fontsize=7.5, loc="lower right")
    fig.suptitle("Ehrliche Prüfung des Bayes'schen Netzes: Kreuzvalidierung, Intervalle, direkte ABM-Prüfung",
                 fontsize=13)
    fig.text(0.5, 0.01, HINWEIS, ha="center", fontsize=9, color="grey")
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(ERG / f"bayes_netz_kalibrierung{ENDUNG}.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
