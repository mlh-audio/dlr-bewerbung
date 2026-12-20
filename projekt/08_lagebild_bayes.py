"""
SCHRITT 8 – Bayes-Update des Lagebilds (inspiriert von ERIMap)
==============================================================

Idee
----
Im Krisenstab weiß niemand, wie stark sich die Bevölkerung gerade gegenseitig "ansteckt"
(Nachbarn sehen Schlangen und gehen selbst los). In unserem Modell ist das der Faktor
`sozial_faktor` (Multiplikator auf den geschätzten Nachbar-Effekt aus Survey + Spiel).
Er entscheidet mit, wie schnell die Läden leer sind und wie viele Menschen unversorgt
bleiben (den Schwellenwert von θ im Ensemble gibt das Skript beim Lauf aus).

Beobachten kann der Krisenstab aber etwas anderes: Lagemeldungen, wie viele Menschen am
Supermarkt und an der Anlaufstelle anstehen – stündlich, und ungenau (Schätzungen von
Einsatzkräften, Kamerabilder). Dieses Skript zeigt, wie man daraus

  1. stündlich die Stärke der sozialen Ansteckung schätzt (Bayes-Update) und
  2. mit dieser Schätzung vorhersagt, wie wahrscheinlich in den nächsten 6 bzw. 12 Stunden
     das kritische Ereignis eintritt.

Kritisches Ereignis (seit Cs Nachtrag 10): Nach der Kalibrierung an Berlin 2025 kippt die
Anlaufstelle nicht mehr; der Engpass ist die Versorgung. Ereignis ist deshalb: Der
Versorgungsgrad fällt unter 50 %, d. h. mehr als die Hälfte der Bevölkerung ist in dieser
Stunde nicht mit Essen und Wasser versorgt (abm.py: versorgungsgrad). ANNAHME: 50 % ist
eine leicht vermittelbare Grenze ("die Mehrheit ist unversorgt"), keine Zahl aus der
Literatur. Die alte Definition (Anlaufstelle ≥ 3 h über Kapazität) bleibt mit
EREIGNIS = "kipp" wählbar. Im Code heißen die Variablen aus historischen Gründen noch
"kipp"; gemeint ist immer das gewählte Ereignis.

Bezug zur Abteilung: inspiriert von ERIMap (Schneider, Halekotte, Comes, Lichte & Fiedrich
2025: "Emergency Response Inference Mapping (ERIMap): A Bayesian network-based method for
dynamic observation processing"). Wir kennen davon nur Titel und Kurzbeschreibung. Hier wird
NICHTS davon nachgebaut: ERIMap nutzt laut Titel ein Bayes'sches Netz; dieses Skript ist eine
bewusst einfache, eigene Variante mit nur EINEM unbekannten Parameter auf einem Gitter.
Gemeinsam ist nur die Grundidee "Beobachtungen laufend verarbeiten und das Lagebild per
Bayes aktualisieren". Im Resilienz-Framework (Lichte, Sill Torres & Engler 2022) gehört das
zu "Überwachen" (Beobachtungen) und "Lernen" (Parameter mit neuen Daten aktualisieren).

Methode (Schritt für Schritt)
-----------------------------
A) Ensemble: Für jeden Wert θ auf einem Gitter (0 bis 3 in Schritten von 0,1) wird das ABM
   viele Male simuliert. Daraus kennen wir für jede Stunde h:
      μ_θ(h) = mittlere Zahl Anstehender,  σ²_θ(h) = Streuung zwischen den Läufen.
   Das ABM hat keine Formel für die Likelihood (zu viele Zufallsschritte). Deshalb wird sie
   aus Simulationen angenähert: "synthetische Likelihood" (Wood 2010, Nature 466,
   1102–1104, geprüft). Annahme: Normalverteilung mit Mittel μ_θ(h) und Varianz
   σ²_θ(h) + Messrauschen².

B) Prior: Vor der Krise wissen wir aus Survey und Spiel: θ ≈ 1 (der geschätzte Effekt), aber
   die Lage kann anders sein als die Befragung (Absichts-Verhaltens-Lücke, andere Region).
   Prior: Log-Normal mit Median 1 und sd(log θ) = 0,5 -> 90 % zwischen etwa 0,44 und 2,3.

C) Bayes-Update jede Stunde t:
      Posterior_t(θ) ∝ Prior(θ) · Π_{h ≤ t} Π_{Service s} N( y_s(h) | μ_θ,s(h), σ²_θ,s(h) + τ_s(h)² )
   Auf dem Gitter ist das nur Multiplizieren und Normieren (Gitter-Approximation).
   Die Likelihood wird mit einem Exponenten τ < 1 gedämpft ("Temperierung"):
      Posterior_t(θ) ∝ Prior(θ) · L_t(θ)^τ
   Warum? Die Stunden sind NICHT unabhängig (wer jetzt in der Schlange steht, steht oft
   auch in einer Stunde noch da; Wellen wiederholen sich nach etwa 24 h). Das Produkt über
   die Stunden zählt dieselbe Information dann mehrfach, und die Posterior wird zu schmal.
   τ wird nicht mehr von Hand gesetzt (früher 0,5), sondern in zwei Schritten bestimmt:
     (1) Begründung: Bei Fehlern mit Autokorrelation ρ (Lag 1) entsprechen n abhängige
         Stunden etwa n·(1−ρ)/(1+ρ) unabhängigen ("effektive Stichprobengröße" für einen
         AR(1)-Prozess). ρ wird aus den Abweichungen der Ensemble-Läufe von ihrem Mittel
         geschätzt -> τ_AR1 = (1−ρ)/(1+ρ). Das ist eine Untergrenze für die Korrektur, weil
         die 24-h-Wellen eine längere Abhängigkeit erzeugen als AR(1) annimmt.
     (2) Schätzung: Auf eigenen Abstimmungs-Läufen (θ aus dem Prior, NICHT dieselben wie in
         der Prüfung in Teil E) wird das größte τ gewählt, bei dem das 90-%-Intervall den
         wahren Wert sowohl über die ganze Krise als auch in der zweiten Hälfte (36–72 h)
         in mindestens 90 % der Fälle enthält. Größtes τ heißt: so viel Information wie
         möglich nutzen, ohne zu optimistisch zu werden.
   Zusätzlich geht der Monte-Carlo-Fehler des Ensemble-Mittels (Varianz / Anzahl Läufe)
   in die Varianz ein; mit wachsender Zahl von Stunden fällt auch dieser kleine Fehler
   ins Gewicht.

D) Vorhersage: Für jedes θ zählen wir im Ensemble, in welchem Anteil der Läufe in den
   Stunden t+1 … t+H das kritische Ereignis (siehe oben) eintritt.
      P(Ereignis in den nächsten H Stunden) = Σ_θ Posterior_t(θ) · Anteil_θ(t, H)
   Zum Vergleich: dieselbe Vorhersage NUR mit dem Prior (ohne Lagemeldungen).

E) Ehrliche Prüfung (Kalibrierung): Viele "wahre" Läufe mit zufälligem θ aus dem Prior.
   - Liegt das wahre θ in ca. 90 % der Fälle im 90-%-Intervall? (Vorher, mit τ = 0,5 von
     Hand, waren es nach 48 h nur 84 % – die Intervalle waren zu schmal.)
   - Abdeckung je Stunde mit 90-%-Wilson-Intervall (bei 100 Prüf-Lagen schwankt ein Anteil
     von 90 % schon zufällig um etwa ± 5 Prozentpunkte).
   - Brier Skill Score (BSS, gegen die Vorhersage nur mit Prior) und Log-Score der
     12-h-Vorhersage, gesamt mit 90-%-Bootstrap-Intervall über die Prüf-Lagen. Je Stunde
     nur dort, wo das Kippen im Fenster weder fast nie noch fast immer eintritt
     (Grundrate 5–95 %); sonst ist ein Skill Score nicht sinnvoll definiert.
   - Fehlspezifikation: Dieselbe Prüfung mit Lagen, in denen der Supermarkt in
     Wirklichkeit nur 80 % der angenommenen Kapazität hat (z. B. weniger Personal, nur
     eine Kasse mit Notstrom). Das Ensemble kennt das nicht. Der Supermarkt ist seit
     Nachtrag 10 der Engpass und wird beobachtet; das ist also der strengere Test. So sieht man, wie robust das Update ist, wenn das Modell
     nicht stimmt ("perfektes Modell" ist sonst eine Schönfärbung).
   (Bis Nachtrag 10 traf die Fehlspezifikation die Anlaufstelle; sie ist aber kein Engpass
   mehr und blieb wirkungslos.)
   Zu τ: Die AR(1)-Formel τ = (1−ρ)/(1+ρ) betrachtet nur die Abhängigkeit von Stunde zu
   Stunde. Die Ensemble-Abweichungen hängen aber über längere Zeit zusammen (Tag-Nacht-
   Wellen, Läufe, die früh "hoch" liegen, bleiben hoch). Deshalb kann das geschätzte τ
   deutlich unter τ_AR1 liegen; maßgeblich ist das geschätzte (Abdeckung ≥ 90 %).

Was die Prüfung zeigt (Endlauf 20.12.2026, Modell V2, ganze Stadt, Grundszenario R0 von V2)
------------------------------------------------------------------------------------------
- 16 Gitterwerte × 40 Läufe + 60 Abstimm- + 2 × 60 Prüfläufe mit 56.060 Agenten, 6 min (8 Kerne).
- Schwellenwert im Ensemble: ab θ ≈ 0,8 fällt der Versorgungsgrad in mehr als der Hälfte der
  Läufe einmal unter 50 %. Das Grundszenario (θ = 1) liegt also knapp darüber.
- Temperierung τ = 0,90 (τ_AR1 = 0,50). Die Regel nimmt das größte τ mit Abdeckung ≥ 90 % in
  den Abstimmläufen; dort lag die Abdeckung bei genau 90 %. In den 60 unabhängigen Prüfläufen
  sind es 85–92 % je Stunde (im Mittel 88 %), also knapp unter dem Soll, aber innerhalb des
  Wilson-Intervalls. Ein vorsichtigeres τ (0,6) gäbe ≈ 93 % bei etwas breiteren Intervallen.
- Das Update ist schnell: Nach 12 h ist θ auf ±0,2 eingegrenzt (Intervallbreite 0,38, nach
  24 h 0,29).
- 12-h-Vorhersage des Ereignisses: BSS 0,85 [0,79; 0,91] gegen die Vorhersage nur mit dem
  Prior; je Stunde (Grundrate 5–95 %) 0,69–0,96; Log-Score 0,10 statt 0,46.
- Fehlspezifikation (Supermarkt in Wirklichkeit mit 80 % Kapazität): Die θ-Intervalle treffen
  nur noch zu 52 %, weil das Update die längeren Schlangen fälschlich einer stärkeren
  Ansteckung zuschreibt. Die Vorhersage bleibt brauchbar (BSS 0,70 [0,60; 0,79]). Lehre wie
  in V1: Die Vorhersage ist robuster als die Deutung des Parameters.

Grenzen (bewusst einfach)
-------------------------
- Nur ein unbekannter Parameter. Alle anderen (Kapazitäten, Vorräte, Warnzeitpunkt) gelten
  als bekannt. In Wirklichkeit sind sie es nicht -> die Unsicherheit wird unterschätzt.
- θ ist über die Krise konstant. Ein Gerücht, das die Ansteckung plötzlich steigert, kann
  dieses Modell nicht abbilden (dafür bräuchte man ein Zustandsraummodell/Partikelfilter).
- Die Vorhersage nutzt nur θ, nicht den aktuellen Zustand der Agenten (wer gerade schon
  versorgt ist). Ein Partikelfilter, der auch die Agentenzustände mitführt, wäre der
  nächste Schritt.
- Das Modell, das die Daten erzeugt, ist dasselbe, mit dem geschätzt wird ("perfektes
  Modell"). Mit echten Lagemeldungen wäre das nicht so.

ALLE DATEN SIND SIMULIERT, auch die "Lagemeldungen". Die Zahlen zeigen, wie die Methode
funktioniert, nicht wie sich echte Menschen verhalten.

Erzeugt in ergebnisse/:
  lagebild_bayes.png         – zwei Beispiel-Lagen: Beobachtungen, Posterior von θ, Kipp-Wahrscheinlichkeit
  lagebild_posterior.png     – wie die Posterior-Verteilung mit jeder Stunde schmaler wird
  lagebild_kalibrierung.png  – Abdeckung der Intervalle und Brier-Score (ehrliche Prüfung)
  lagebild_bayes.csv         – Zahlen pro Stunde für beide Beispiel-Lagen (z. B. für die Web-Demo)
  lagebild_kalibrierung.csv  – Kennzahlen der Kalibrierung

Starten:  .venv/bin/python 08_lagebild_bayes.py             (Laufzeit steht am Ende der Ausgabe)
          .venv/bin/python 08_lagebild_bayes.py --schnell   (Rauchtest; alle Ausgaben
                                                         mit Endung _rauchtest)
"""
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                    # ohne Fenster, nur Dateien schreiben
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Nur Funktionen aus abm.py werden benutzt; abm.py selbst wird hier nicht verändert.
import abm
from abm import lade, simuliere, szenario_zusammenbauen

START = time.time()
SCHNELL = "--schnell" in sys.argv
ERG = Path(__file__).parent / "ergebnisse"
ERG.mkdir(exist_ok=True)
HINWEIS = ("Simulierte Daten (auch die Lagemeldungen) · Modell V2, synthetische Bevölkerung Sankt Augustin · "
           "vereinfachte, von ERIMap inspirierte Idee")
# Im Schnell-Modus (grobes Gitter, kleines Ensemble) bekommen alle Ausgaben die Endung
# "_rauchtest", damit die richtigen Grafiken nicht überschrieben werden (wie in 06).
ENDUNG = "_rauchtest" if SCHNELL else ""
if SCHNELL:
    HINWEIS += " · RAUCHTEST (grobes Gitter, kleines Ensemble)"

# Modell Version 2 (seit 20.12.2026): Das Update läuft jetzt auf dem aktuellen Modell, also mit
# der synthetischen Bevölkerung von Sankt Augustin (56.060 Agenten, Replikat = Seed mod 20 + 1)
# und den V2-Grundeinstellungen aller Zellen von Design A (v2_basis in daten/szenario.json:
# Netz der Bevölkerung mit komplexer Ansteckung, KRITIS, Kräfte-Pools, Winter-Notruf ...).
# Grundlage ist das Grundszenario R0 von V2 (alle Design-A-Faktoren auf Stufe 0); θ ist der
# Faktor H (sozial_faktor, in V2 auf den Netz-Hinweisreiz). Früher lief 08 auf dem 2.500er-
# Gitter, weil die Bevölkerung zu langsam war; mit dem V2-Rechenkern (≈ 3–4 s je Lauf) und
# einem kleineren Ensemble (unten begründet) geht es jetzt mit der echten Stadt.
FAKTOREN_V2, BASIS_V2 = abm.faktoren_laden()
abm.bevoelkerung_aktivieren(True, **BASIS_V2["bevoelkerung"])
param, personen = lade()
if abm.bevoelkerung_laden(1) is None:
    sys.exit("Keine synthetische Bevölkerung gefunden – 08 braucht sie seit Version 2.")
REPLIKATE = abm.BEVOELKERUNG["replikate"]
for _r in range(1, REPLIKATE + 1):         # vor dem Fork laden: alle Prozesse teilen den Speicher
    abm.bevoelkerung_laden(_r)
EINWOHNER = len(abm.bevoelkerung_laden(1)[0])

# -------------------------------------------------------------------------------------
# Einstellungen
# -------------------------------------------------------------------------------------
SZENARIO = abm.zelle_szenario({}, FAKTOREN_V2, BASIS_V2)   # R0 in Version 2 (alle Faktoren Stufe 0)
# Wo es Lagemeldungen gibt (Befund S13 der Statistik-Prüfung): Seit Nachtrag 9 haben nur
# 8 % der Tankstellen Notstrom, die Tankstelle ist also faktisch geschlossen und liefert
# kaum Information. Wir beobachten deshalb die beiden Orte, an denen im Szenario wirklich
# Menschen anstehen und an denen jemand zählen kann:
#   einkaufen    = Supermarkt (mit Notstrom; Personal kann die Schlange schätzen)
#   anlaufstelle = Leuchtturm/Anlaufstelle (vom Krisenstab besetzt, Funkkontakt; zugleich
#                  der Ort, an dem das Kippen definiert ist; die Meldung zeigt also direkt
#                  den Zustand, über den wir eine Prognose wollen – realistisch, aber das
#                  Lagebild muss dann vor allem die Zukunft (nächste 6/12 h) vorhersagen)
BEOBACHTET = ["einkaufen", "anlaufstelle"]
# Ensemble-Größe (V2): 16 Gitterwerte × 40 Läufe. Begründung: Die synthetische Likelihood braucht
# je θ nur Mittel und Streuung; mit der ganzen Stadt streuen die Läufe je θ wenig (die Streuung
# innerhalb einer Zelle von Design A ist ≤ 1 % der Gesamtstreuung von Y2), 40 Läufe schätzen
# sie also stabil. Die Schrittweite 0,2 ist feiner als die Unsicherheit der θ-Schätzung nach
# wenigen Stunden (Intervallbreite > 0,3). Der Ensemble-Fehler geht über (1 + 1/n) in die Varianz.
SCHRITT_GITTER = 0.5 if SCHNELL else 0.2
GITTER = np.round(np.arange(0.0, 3.0 + 1e-9, SCHRITT_GITTER), 2)   # mögliche Werte von θ
LAEUFE_JE_WERT = 8 if SCHNELL else 40        # Ensemble-Größe pro Gitterwert
PRIOR_MEDIAN, PRIOR_SD_LOG = 1.0, 0.5         # Prior aus Survey + Spiel (siehe Kopf)
# Messfehler: sd = 15 % des Werts + 2 Personen je 2.500 Einwohner (wie früher am Gitter,
# auf die ganze Stadt hochgerechnet, damit die Meldung gleich ungenau bleibt)
RAUSCHEN_REL, RAUSCHEN_ABS = 0.15, 2.0 * EINWOHNER / 2500
TAU_GITTER = np.round(np.arange(0.05, 1.0001, 0.05), 2)   # Kandidaten für die Temperierung τ
ABSTIMM_LAEUFE = 10 if SCHNELL else 60        # eigene Läufe nur zur Wahl von τ
PROZESSE = int(os.environ.get("ABM_PROZESSE", max(1, min(8, (mp.cpu_count() or 2) - 1))))  # parallel
HORIZONTE = (6, 12)                           # Vorhersage-Fenster in Stunden
# Kipp-Definition: dieselbe wie in abm.py (abm.gekippt / abm.kipp_stunde), damit 05, 08, 09
# und 10 dasselbe meinen. Seit Nachtrag 9: Die Anlaufstelle (KAT-Leuchtturm) ist mindestens
# 3 Stunden am Stück überlastet. Begründung (aus abm.py): Die Läden sind mit realistischem
# Notstrom fast immer überlastet; die Anlaufstelle ist die Stelle, die die Stadt plant.
KIPP_SERVICES = list(getattr(abm, "KIPP_SERVICES", ["anlaufstelle"]))
MIN_STUNDEN = getattr(abm, "KIPP_MIN_STUNDEN", 3)
EREIGNIS = "versorgung"            # "versorgung" (seit Nachtrag 10) oder "kipp" (alt)
VERSORGUNG_SCHWELLE = 0.5          # Ereignis: Versorgungsgrad < 50 % (Begründung im Kopf)
EREIGNIS_TEXT = (f"Versorgungsgrad < {VERSORGUNG_SCHWELLE:.0%}" if EREIGNIS == "versorgung"
                 else f"{'/'.join(KIPP_SERVICES)} ≥ {MIN_STUNDEN} h am Stück überlastet")
BEISPIELE = {"ruhige Lage (θ = 0,8)": 0.8, "kritische Lage (θ = 1,8)": 1.8}
KALIBRIERUNG_LAEUFE = 10 if SCHNELL else 60

STUNDEN = szenario_zusammenbauen(SZENARIO)["stunden"]
print(f"Gitter: {len(GITTER)} Werte von θ, je {LAEUFE_JE_WERT} Läufe, {STUNDEN} Stunden"
      + ("  (--schnell)" if SCHNELL else ""))


# -------------------------------------------------------------------------------------
# Hilfsfunktionen
# -------------------------------------------------------------------------------------
def anhaltend_ueberlastet(df):
    """Für jede Stunde: Gehört sie zu einer Phase, in der ein Kipp-Service (abm.KIPP_SERVICES)
    mindestens MIN_STUNDEN Stunden am Stück überlastet ist (Kritikalität > 1)?
    Das ist dieselbe Regel wie abm.kipp_stunde(), nur für JEDE Stunde statt nur für den
    Beginn – die Vorhersage "kippt es in den nächsten 6/12 h?" braucht den ganzen Verlauf."""
    ergebnis = np.zeros(len(df), bool)
    for spalte in [f"kritikalitaet_{a}" for a in KIPP_SERVICES]:
        ueber = df[spalte].to_numpy() > 1
        i = 0
        while i < len(ueber):
            if ueber[i]:
                j = i
                while j < len(ueber) and ueber[j]:
                    j += 1
                if j - i >= MIN_STUNDEN:          # Serie lang genug -> zählt als gekippt
                    ergebnis[i:j] = True
                i = j
            else:
                i += 1
    return ergebnis


def ereignis_je_stunde(df):
    """Für jede Stunde: Tritt das kritische Ereignis ein? (EREIGNIS, siehe Kopf)"""
    if EREIGNIS == "versorgung":
        return df["versorgungsgrad"].to_numpy() < VERSORGUNG_SCHWELLE
    return anhaltend_ueberlastet(df)


def lauf(theta, seed, mit_kapazitaet=False, extra=None):
    """Ein ABM-Lauf mit sozialem Faktor θ. Zurück: Anstehende an den beobachteten Services
    (Stunden × Services) und die Kipp-Markierung je Stunde.
    Mit mit_kapazitaet=True zusätzlich die Kapazität je Stunde und Service (für die Grafik):
    Liefert abm.py eine Spalte 'kapazitaet_eff_<service>' (z. B. weil Notstrom fehlt oder
    der Diesel ausgeht), wird sie benutzt, sonst die feste Kapazität aus dem Szenario."""
    df = simuliere(param, personen, {**SZENARIO, **(extra or {}), "sozial_faktor": float(theta)},
                   seed=seed)
    anstehend = df[[f"nachfrage_{s}" for s in BEOBACHTET]].to_numpy(float)
    if not mit_kapazitaet:
        return anstehend, ereignis_je_stunde(df)
    kap_fest = szenario_zusammenbauen(SZENARIO)["kapazitaet"]
    kap = np.column_stack([df[f"kapazitaet_eff_{s}"].to_numpy(float) if f"kapazitaet_eff_{s}" in df
                           else np.full(len(df), float(kap_fest[s])) for s in BEOBACHTET])
    return anstehend, ereignis_je_stunde(df), kap


def messrauschen_sd(x):
    """Standardabweichung des Messfehlers einer Lagemeldung bei wahrem Wert x."""
    return RAUSCHEN_REL * x + RAUSCHEN_ABS


def beobachte(anstehend, rng):
    """Aus der wahren Zahl Anstehender wird eine ungenaue Lagemeldung (gerundet, ≥ 0)."""
    y = anstehend + rng.normal(0, messrauschen_sd(anstehend))
    return np.maximum(np.round(y), 0)


def ereignis_im_fenster(kipp, H):
    """kipp: Array (..., Stunden) mit True = anhaltend überlastet.
    Zurück: Array (..., Stunden + 1); Eintrag t = 'in den Stunden t+1 … t+H ist das System
    mindestens einmal anhaltend überlastet' (t = 0 heißt: vor der ersten Lagemeldung).
    Gegen Ende der 72 h wird das Fenster kürzer."""
    T = kipp.shape[-1]
    aus = np.zeros(kipp.shape[:-1] + (T + 1,), bool)
    for t in range(T + 1):
        aus[..., t] = kipp[..., t:t + H].any(-1)       # Index t … t+H-1 = Stunde t+1 … t+H
    return aus


# =====================================================================================
# A) Ensemble: für jeden Gitterwert viele Läufe
# =====================================================================================
def _lauf_paket(aufgabe):
    """Hilfsfunktion für die parallelen Prozesse: aufgabe = (θ, seed)."""
    return lauf(*aufgabe)


def viele_laeufe(aufgaben):
    """Führt viele Läufe parallel aus. "fork": Die Kindprozesse erben die schon geladenen
    Daten (param, personen), das Skript selbst läuft dort nicht noch einmal."""
    with mp.get_context("fork").Pool(PROZESSE) as pool:
        return pool.map(_lauf_paket, aufgaben, chunksize=8)


print(f"A) Ensemble simulieren ({PROZESSE} Prozesse) ...")
ens_y = np.zeros((len(GITTER), LAEUFE_JE_WERT, STUNDEN, len(BEOBACHTET)))
ens_kipp = np.zeros((len(GITTER), LAEUFE_JE_WERT, STUNDEN), bool)
# Eigene Seeds (ab 100.000), damit das Ensemble nie dieselben Zufallszahlen hat
# wie die "wahren" Läufe weiter unten
aufgaben = [(theta, 100_000 + i * 1_000 + r) for i, theta in enumerate(GITTER)
            for r in range(LAEUFE_JE_WERT)]
for (theta, seed), (y_lauf, kipp_lauf) in zip(aufgaben, viele_laeufe(aufgaben)):
    i, r = divmod(seed - 100_000, 1_000)
    ens_y[i, r], ens_kipp[i, r] = y_lauf, kipp_lauf

# Synthetische Likelihood: Mittel und Streuung über die Läufe je θ, Stunde und Service
MU = ens_y.mean(1)                     # (θ, Stunde, Service)
VAR_MODELL = ens_y.var(1, ddof=1)      # Streuung zwischen Läufen (Zufall im ABM)
# Abweichungen jedes Ensemble-Laufs von seinem Mittel (für die AR(1)-Begründung von τ)
RESIDUEN = ens_y - MU[:, None]


def glaetten_ueber_theta(a):
    """Leichtes Glätten entlang der θ-Achse (Gewichte 1/4, 1/2, 1/4; am Rand nur 2 Nachbarn).
    Grund: Auch 60 Läufe je Wert haben noch Zufallsrauschen; ohne Glätten wird die Posterior
    zackig, obwohl sich das Verhalten zwischen θ = 0,7 und 0,8 kaum ändert."""
    aus = a.copy()
    aus[1:-1] = 0.25 * a[:-2] + 0.5 * a[1:-1] + 0.25 * a[2:]
    aus[0] = (2 * a[0] + a[1]) / 3
    aus[-1] = (2 * a[-1] + a[-2]) / 3
    return aus


MU, VAR_MODELL = glaetten_ueber_theta(MU), glaetten_ueber_theta(VAR_MODELL)

# Kipp-Anteile je θ für beide Horizonte: Anteil der Läufe mit Ereignis im Fenster
ANTEIL = {H: ereignis_im_fenster(ens_kipp, H).mean(1) for H in HORIZONTE}   # (θ, Stunde+1)
P_KIPP_GESAMT = ens_kipp.any(-1).mean(1)        # Kipp-Wahrscheinlichkeit über die 72 h je θ

# Kipppunkt im Ensemble (zur Einordnung): erster Gitterwert mit P(gekippt in 72 h) ≥ 50 %
KIPPPUNKT = GITTER[np.argmax(P_KIPP_GESAMT >= 0.5)] if (P_KIPP_GESAMT >= 0.5).any() else np.nan
print(f"   Schwellenwert im Ensemble (P({EREIGNIS_TEXT} in 72 h) ≥ 50 %): θ ≈ {KIPPPUNKT:.2f}")

# =====================================================================================
# B) Prior
# =====================================================================================
# Log-Normal-Dichte (bis auf eine Konstante); θ = 0 hat bei Log-Normal die Dichte 0
log_prior = np.full(len(GITTER), -np.inf)
pos = GITTER > 0
log_prior[pos] = (-0.5 * ((np.log(GITTER[pos]) - np.log(PRIOR_MEDIAN)) / PRIOR_SD_LOG) ** 2
                  - np.log(GITTER[pos]))
PRIOR = np.exp(log_prior - log_prior[np.isfinite(log_prior)].max())
PRIOR /= PRIOR.sum()


# =====================================================================================
# C) Bayes-Update und D) Vorhersage für eine beobachtete Zeitreihe
# =====================================================================================
# Gesamtvarianz je θ/Stunde/Service: Zufall im ABM + Messfehler + Monte-Carlo-Fehler
# des Ensemble-Mittels (das Mittel aus 60 Läufen ist selbst nur eine Schätzung)
VAR_GESAMT = (VAR_MODELL * (1 + 1 / LAEUFE_JE_WERT) + messrauschen_sd(MU) ** 2 + 1e-6)


def log_likelihood_kumuliert(y):
    """Log-Likelihood aller Meldungen bis Stunde t, für jedes θ: Array (θ, Stunde+1)."""
    ll = (-0.5 * ((y[None] - MU) ** 2 / VAR_GESAMT + np.log(2 * np.pi * VAR_GESAMT))).sum(-1)
    # Kumuliert über die Zeit: Spalte t = alle Meldungen bis einschließlich Stunde t
    return np.concatenate([np.zeros((len(GITTER), 1)), np.cumsum(ll, 1)], 1)


def lagebild(y, tau=None):
    """y: Lagemeldungen (Stunden × Services). Zurück: Posterior für jede Stunde
    (Stunde 0 = Prior) und die Kipp-Vorhersage mit und ohne Lagemeldungen.
    tau: Temperierung; ohne Angabe die in Teil C2 geschätzte."""
    tau = TAU if tau is None else tau
    log_post = log_prior[:, None] + tau * log_likelihood_kumuliert(y)
    log_post -= log_post.max(0, keepdims=True)                   # numerisch stabil
    post = np.exp(log_post)
    post /= post.sum(0, keepdims=True)                           # (θ, Stunde+1)
    vorhersage = {H: (post * ANTEIL[H]).sum(0) for H in HORIZONTE}
    nur_prior = {H: (PRIOR[:, None] * ANTEIL[H]).sum(0) for H in HORIZONTE}
    return post, vorhersage, nur_prior


def zusammenfassen(post):
    """Mittel und 90-%-Intervall (5 %- und 95 %-Quantil) der Posterior je Stunde.
    Jeder Gitterwert steht für eine Zelle der Breite SCHRITT_GITTER (Wert in der Mitte);
    innerhalb der Zelle wird die Wahrscheinlichkeit gleichmäßig verteilt angenommen.
    Dann ist die Verteilungsfunktion an den Zellgrenzen bekannt und dazwischen linear."""
    mittel = (GITTER[:, None] * post).sum(0)
    grenzen = np.concatenate([[GITTER[0] - SCHRITT_GITTER / 2], GITTER + SCHRITT_GITTER / 2])
    kum = np.vstack([np.zeros((1, post.shape[1])), np.cumsum(post, 0)])
    q = lambda p: np.array([np.interp(p, kum[:, t], grenzen) for t in range(post.shape[1])])
    return mittel, q(0.05), q(0.95)


def wahre_laeufe(n, seed_start, rng, extra=None):
    """n "wahre" Lagen mit θ aus dem Prior (auf den Gitterbereich begrenzt), parallel simuliert.
    extra: Overrides, die NUR die wahre Lage betreffen (Fehlspezifikation), nicht das Ensemble.
    Zurück: θ-Werte, Lagemeldungen und Kipp-Markierungen."""
    theta = np.clip(np.exp(rng.normal(np.log(PRIOR_MEDIAN), PRIOR_SD_LOG, n)), GITTER[1], GITTER[-1])
    ergebnisse = viele_laeufe([(th, seed_start + k, False, extra) for k, th in enumerate(theta)])
    y = [beobachte(w, rng) for w, _ in ergebnisse]
    return theta, y, [kp for _, kp in ergebnisse]


def abdeckung(theta, ys, tau):
    """Anteil der Lagen, in denen das wahre θ im 90-%-Intervall liegt, je Stunde."""
    treffer = []
    for th, y in zip(theta, ys):
        _, lo, hi = zusammenfassen(lagebild(y, tau)[0])
        treffer.append((lo <= th) & (th <= hi))
    return np.mean(treffer, 0)


# =====================================================================================
# C2) Temperierung τ begründen und schätzen
# =====================================================================================
print("C2) Temperierung τ bestimmen ...")
# (1) Begründung über die Autokorrelation der Ensemble-Abweichungen (gepoolt über θ,
#     Läufe und Services; standardisiert, damit große und kleine Werte gleich zählen)
z = RESIDUEN / np.sqrt(VAR_MODELL[:, None] + 1e-6)
RHO = float(np.sum(z[:, :, 1:] * z[:, :, :-1]) / np.sum(z[:, :, :-1] ** 2))
TAU_AR1 = (1 - RHO) / (1 + RHO)
print(f"   Autokorrelation (Lag 1) der Ensemble-Abweichungen ρ = {RHO:.2f} "
      f"-> τ_AR1 = (1−ρ)/(1+ρ) = {TAU_AR1:.2f}")
# (2) Schätzung auf eigenen Abstimmungs-Läufen (Seeds ab 70.000, getrennt von Teil E)
th_abst, y_abst, _ = wahre_laeufe(ABSTIMM_LAEUFE, 70_000, np.random.default_rng(77))
STUNDE = np.arange(STUNDEN + 1)
TAU_TABELLE = []
for tau in TAU_GITTER:
    a = abdeckung(th_abst, y_abst, tau)
    TAU_TABELLE.append({"tau": tau, "abdeckung_1_72h": a[1:].mean(),
                        "abdeckung_36_72h": a[STUNDE >= 36].mean()})
TAU_TABELLE = pd.DataFrame(TAU_TABELLE)
ok = (TAU_TABELLE.abdeckung_1_72h >= 0.9) & (TAU_TABELLE.abdeckung_36_72h >= 0.9)
# Größtes τ, das beide Bedingungen erfüllt; erfüllt keines sie, das kleinste (vorsichtigste)
TAU = float(TAU_TABELLE.tau[ok].max()) if ok.any() else float(TAU_GITTER.min())
print(f"   geschätzte Temperierung τ = {TAU:.2f} (Abstimmung mit {ABSTIMM_LAEUFE} eigenen Läufen; "
      f"zum Vergleich τ_AR1 = {TAU_AR1:.2f})")


# =====================================================================================
# Zwei Beispiel-Lagen
# =====================================================================================
print("C/D) Zwei Beispiel-Lagen auswerten ...")
beispiele, zeilen = {}, []
for k, (name, theta_wahr) in enumerate(BEISPIELE.items()):
    wahr, kipp_wahr, kap_verlauf = lauf(theta_wahr, seed=9_000 + k, mit_kapazitaet=True)
    y = beobachte(wahr, np.random.default_rng(500 + k))
    post, vorh, prior_v = lagebild(y)
    mittel, lo, hi = zusammenfassen(post)
    wahre_fenster = {H: ereignis_im_fenster(kipp_wahr, H) for H in HORIZONTE}
    beispiele[name] = dict(theta=theta_wahr, wahr=wahr, kap=kap_verlauf, y=y, kipp=kipp_wahr, post=post,
                           mittel=mittel, lo=lo, hi=hi, vorh=vorh, prior_v=prior_v)
    for t in range(STUNDEN + 1):
        z = {"lage": name, "theta_wahr": theta_wahr, "stunde": t,
             "theta_mittel": mittel[t], "theta_5": lo[t], "theta_95": hi[t],
             "anhaltend_ueberlastet_wahr": bool(kipp_wahr[t - 1]) if t > 0 else False}
        for j, s in enumerate(BEOBACHTET):
            z[f"anstehend_{s}_wahr"] = wahr[t - 1, j] if t > 0 else np.nan
            z[f"anstehend_{s}_meldung"] = y[t - 1, j] if t > 0 else np.nan
        for H in HORIZONTE:
            z[f"p_kipp_{H}h"] = vorh[H][t]
            z[f"p_kipp_{H}h_nur_prior"] = prior_v[H][t]
            z[f"kipp_{H}h_eingetreten"] = bool(wahre_fenster[H][t])
        zeilen.append(z)
    erste = np.argmax(kipp_wahr) + 1 if kipp_wahr.any() else None
    warn = np.argmax(vorh[12] >= 0.5) if (vorh[12] >= 0.5).any() else None
    print(f"   {name}: θ-Schätzung nach 12 h {mittel[12]:.2f} [{lo[12]:.2f}; {hi[12]:.2f}], "
          f"nach 24 h {mittel[24]:.2f} [{lo[24]:.2f}; {hi[24]:.2f}]; "
          f"erstes Ereignis in Stunde: {erste}; P(Ereignis in 12 h) ≥ 50 % ab Stunde: {warn}")
pd.DataFrame(zeilen).to_csv(ERG / f"lagebild_bayes{ENDUNG}.csv", index=False, float_format="%.4f")


# =====================================================================================
# Grafik 1: Lagebild über die Zeit für beide Beispiel-Lagen
# =====================================================================================
farben_s = dict(zip(BEOBACHTET, ["tab:orange", "tab:purple"]))
fig, axs = plt.subplots(3, 2, figsize=(14, 11), sharex=True)
for spalte, (name, b) in enumerate(beispiele.items()):
    h = np.arange(1, STUNDEN + 1)
    t = np.arange(0, STUNDEN + 1)
    # Schattierung: Stunden, in denen das System wirklich anhaltend überlastet war
    warnung_ab = szenario_zusammenbauen(SZENARIO)["warnung_ab"]
    for zeile in range(3):
        ax = axs[zeile, spalte]
        for stunde in h[b["kipp"]]:
            ax.axvspan(stunde - 0.5, stunde + 0.5, color="red", alpha=0.08, lw=0)
        if warnung_ab is not None:
            ax.axvline(warnung_ab, c="grey", lw=0.8, ls="-.")
            if zeile == 0:
                ax.text(warnung_ab + 0.5, ax.get_ylim()[1] * 0.97, "Warnung", fontsize=8,
                        color="grey", va="top")

    # (1) Was der Krisenstab sieht: Lagemeldungen (Punkte) – und was er nicht sieht (Linie)
    ax = axs[0, spalte]
    for j, s in enumerate(BEOBACHTET):
        ax.plot(h, b["wahr"][:, j], c=farben_s[s], lw=1, alpha=0.6)
        ax.scatter(h, b["y"][:, j], s=10, c=farben_s[s], label=f"Meldung {s}")
        ax.step(h, b["kap"][:, j], where="mid", c=farben_s[s], ls=":", lw=1)
    ax.set_title(f"{name}\nLagemeldungen (Punkte) · wahre Zahl, unbeobachtet (Linie) · "
                 "Kapazität (gepunktet)", fontsize=10)
    ax.set_ylabel("Anstehende")
    ax.legend(fontsize=8, loc="upper right")

    # (2) Schätzung der sozialen Ansteckung θ
    ax = axs[1, spalte]
    ax.fill_between(t, b["lo"], b["hi"], color="tab:blue", alpha=0.25, label="Posterior 90 %-Intervall")
    ax.plot(t, b["mittel"], c="tab:blue", lw=2, label="Posterior-Mittel")
    ax.axhline(b["theta"], c="k", ls="--", lw=1.5, label=f"wahrer Wert θ = {b['theta']}")
    ax.axhline(KIPPPUNKT, c="red", ls=":", lw=1.2, label=f"Schwellenwert im Ensemble ≈ {KIPPPUNKT:.1f}")
    ax.set_ylim(0, GITTER.max())
    ax.set_ylabel("sozialer Faktor θ")
    ax.set_title("Bayes-Update: Stärke der sozialen Ansteckung (Stunde 0 = Prior aus Survey + Spiel)",
                 fontsize=10)
    ax.legend(fontsize=8, loc="upper right")

    # (3) Kipp-Wahrscheinlichkeit für die nächsten 6 und 12 Stunden
    ax = axs[2, spalte]
    for H, stil in zip(HORIZONTE, ["-", "--"]):
        ax.plot(t, b["vorh"][H] * 100, c="tab:red", ls=stil, lw=2, label=f"mit Lagemeldungen, {H} h")
        ax.plot(t, b["prior_v"][H] * 100, c="grey", ls=stil, lw=1, label=f"nur Prior, {H} h")
    ax.axhline(50, c="k", lw=0.5, alpha=0.4)
    ax.set_ylim(-3, 103)
    ax.set_ylabel("P(Ereignis) in %")
    ax.set_xlabel("Stunde seit Stromausfall (Vorhersage ab dieser Stunde)")
    ax.set_title(f"Vorhersage: P({EREIGNIS_TEXT} in den nächsten 6/12 h)\n"
                 "rot hinterlegt = Ereignis tatsächlich eingetreten", fontsize=10)
    ax.legend(fontsize=8, loc="upper right")
fig.suptitle("Bayes-Update des Lagebilds – vereinfachte, von ERIMap inspirierte Idee "
             "(Gitter-Approximation, ein Parameter)", fontsize=13)
fig.text(0.5, 0.005, HINWEIS, ha="center", fontsize=9, color="grey")
fig.tight_layout(rect=(0, 0.015, 1, 0.97))
fig.savefig(ERG / f"lagebild_bayes{ENDUNG}.png", dpi=130)
plt.close(fig)


# =====================================================================================
# Grafik 2: Posterior-Verteilungen zu ausgewählten Stunden
# =====================================================================================
zeitpunkte = [0, 6, 12, 18, 24, 48]
fig, axs = plt.subplots(1, 2, figsize=(14, 4.5), sharey=True)
farben_t = plt.cm.viridis(np.linspace(0, 0.9, len(zeitpunkte)))
for ax, (name, b) in zip(axs, beispiele.items()):
    for f, tp in zip(farben_t, zeitpunkte):
        ax.plot(GITTER, b["post"][:, tp] / SCHRITT_GITTER, c=f, lw=2,
                label="Prior (0 h)" if tp == 0 else f"nach {tp} h")
    ax.axvline(b["theta"], c="k", ls="--", lw=1.5, label="wahrer Wert")
    ax.axvline(KIPPPUNKT, c="red", ls=":", lw=1.2, label="Schwellenwert (Ensemble)")
    ax.set_title(name)
    ax.set_xlabel("sozialer Faktor θ")
    ax.legend(fontsize=8)
axs[0].set_ylabel("Posterior-Dichte")
fig.suptitle("Mit jeder Stunde Lagemeldungen wird die Verteilung schmaler (Bayes-Update auf dem Gitter)")
fig.text(0.5, 0.005, HINWEIS, ha="center", fontsize=9, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 0.95))
fig.savefig(ERG / f"lagebild_posterior{ENDUNG}.png", dpi=130)
plt.close(fig)


# =====================================================================================
# E) Kalibrierung: Stimmen Intervalle und Wahrscheinlichkeiten?
# =====================================================================================
print(f"E) Kalibrierung mit {KALIBRIERUNG_LAEUFE} wahren Läufen (θ zufällig aus dem Prior) ...")
H_K = max(HORIZONTE)


def pruefen(extra=None, seed_start=50_000, seed_rng=2024):
    """Prüf-Lagen simulieren und auswerten. Zurück: Abdeckung, Intervallbreite,
    Vorhersagen mit/ohne Lagemeldungen und eingetretene Ereignisse (je Lage × Stunde)."""
    rng = np.random.default_rng(seed_rng)
    theta_wahr, y_kal, kipp_kal = wahre_laeufe(KALIBRIERUNG_LAEUFE, seed_start, rng, extra)
    abg = np.zeros((KALIBRIERUNG_LAEUFE, STUNDEN + 1), bool)
    br = np.zeros((KALIBRIERUNG_LAEUFE, STUNDEN + 1))
    pm = np.zeros((KALIBRIERUNG_LAEUFE, STUNDEN + 1))
    po = np.zeros_like(pm)
    ein = np.zeros_like(pm, dtype=bool)
    for k, (th, y, kipp_wahr) in enumerate(zip(theta_wahr, y_kal, kipp_kal)):
        post, vorh, prior_v = lagebild(y)
        _, lo, hi = zusammenfassen(post)
        abg[k] = (lo <= th) & (th <= hi)
        br[k] = hi - lo
        pm[k], po[k] = vorh[H_K], prior_v[H_K]
        ein[k] = ereignis_im_fenster(kipp_wahr, H_K)
    return abg, br, pm, po, ein


abgedeckt, breite, p_mit, p_ohne, eingetreten = pruefen()
# Fehlspezifikation: Supermarkt hat in Wirklichkeit nur 80 % der Kapazität
_kap = dict(szenario_zusammenbauen(SZENARIO)["kapazitaet"])
_kap["einkaufen"] = 0.8 * _kap["einkaufen"]
print("   ... und Fehlspezifikation (Supermarkt in Wirklichkeit nur 80 % Kapazität)")
abg_f, _, p_mit_f, p_ohne_f, ein_f = pruefen({"kapazitaet": _kap}, 60_000, 2025)

# Nur Stunden, für die das 12-h-Fenster noch vollständig in den 72 h liegt
gueltig = np.arange(STUNDEN + 1) <= STUNDEN - H_K
brier_mit = ((p_mit - eingetreten) ** 2)[:, gueltig].mean(0)
brier_ohne = ((p_ohne - eingetreten) ** 2)[:, gueltig].mean(0)
# Bei seltenem Kippen ist der Brier-Score allein wenig aussagekräftig (eine Vorhersage
# "immer 0 %" ist dann schon fast perfekt). Wir berichten deshalb zusätzlich:
#  * Brier Skill Score BSS = 1 − Brier(mit) / Brier(nur Prior). Die Vergleichsgröße ist die
#    Vorhersage ohne Lagemeldungen ("Klimatologie"). 0 = Meldungen helfen nicht,
#    1 = perfekt, < 0 = Meldungen schaden. Über alle gültigen Stunden zusammen gerechnet,
#    weil einzelne Stunden kaum Kipp-Ereignisse enthalten.
#  * Log-Score = mittlere negative Log-Wahrscheinlichkeit des Eingetretenen (kleiner =
#    besser); bestraft eine sichere Fehlvorhersage ("0 %", und es kippt doch) sehr stark.
EPS = 1e-4
def log_score(p, e):
    p = np.clip(p, EPS, 1 - EPS)
    return -np.where(e, np.log(p), np.log(1 - p))
bss_gesamt = 1 - ((p_mit - eingetreten) ** 2)[:, gueltig].mean() / max(
    ((p_ohne - eingetreten) ** 2)[:, gueltig].mean(), 1e-12)
log_mit = log_score(p_mit, eingetreten)[:, gueltig].mean(0)
log_ohne = log_score(p_ohne, eingetreten)[:, gueltig].mean(0)
anteil_kipp = eingetreten[:, gueltig].mean()


def bss_mit_intervall(pm, po, ein, n_boot=2000, seed=7):
    """BSS über alle gültigen Stunden, 90-%-Intervall per Bootstrap über die Prüf-Lagen
    (eine Lage = ein Fall; die Stunden einer Lage hängen zusammen und bleiben beisammen)."""
    fm = ((pm - ein) ** 2)[:, gueltig].mean(1)
    fo = ((po - ein) ** 2)[:, gueltig].mean(1)
    wert = 1 - fm.mean() / max(fo.mean(), 1e-12)
    r = np.random.default_rng(seed)
    boot = []
    for _ in range(n_boot):
        i = r.integers(0, len(fm), len(fm))
        boot.append(1 - fm[i].mean() / max(fo[i].mean(), 1e-12))
    return wert, np.quantile(boot, 0.05), np.quantile(boot, 0.95)


def wilson(k, n, z=1.645):
    """90-%-Wilson-Intervall für einen Anteil k/n."""
    p = k / n
    m = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    h = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return m - h, m + h


bss_gesamt, bss_lo, bss_hi = bss_mit_intervall(p_mit, p_ohne, eingetreten)
bss_f, bss_f_lo, bss_f_hi = bss_mit_intervall(p_mit_f, p_ohne_f, ein_f)
abd_lo, abd_hi = wilson(abgedeckt.sum(0), KALIBRIERUNG_LAEUFE)
# Skill je Stunde nur, wo die Grundrate im Fenster zwischen 5 % und 95 % liegt
grundrate_h = eingetreten.mean(0)
sinnvoll = gueltig & (grundrate_h >= 0.05) & (grundrate_h <= 0.95)
bss_h = np.full(STUNDEN + 1, np.nan)
for t in np.where(sinnvoll)[0]:
    bss_h[t] = 1 - ((p_mit[:, t] - eingetreten[:, t]) ** 2).mean() / max(
        ((p_ohne[:, t] - eingetreten[:, t]) ** 2).mean(), 1e-12)
print(f"   {H_K}-h-Vorhersage über alle Stunden: Ereignis-Anteil {anteil_kipp:.1%}, "
      f"Brier mit/ohne {((p_mit - eingetreten) ** 2)[:, gueltig].mean():.4f}/"
      f"{((p_ohne - eingetreten) ** 2)[:, gueltig].mean():.4f}, "
      f"BSS {bss_gesamt:.2f} [90 %: {bss_lo:.2f}; {bss_hi:.2f}], "
      f"Log-Score mit/ohne {log_mit.mean():.3f}/{log_ohne.mean():.3f}")
print(f"   Stunden mit sinnvoller Grundrate (5–95 %): {sinnvoll.sum()} von {gueltig.sum()}; "
      f"dort BSS je Stunde zwischen {np.nanmin(bss_h):.2f} und {np.nanmax(bss_h):.2f}")
print(f"   Fehlspezifikation (Supermarkt-Kapazität 80 %): mittlere Abdeckung {abg_f[:, 1:].mean():.0%} "
      f"(richtig spezifiziert {abgedeckt[:, 1:].mean():.0%}), "
      f"BSS {bss_f:.2f} [90 %: {bss_f_lo:.2f}; {bss_f_hi:.2f}]")
kal = pd.DataFrame({"stunde": np.arange(STUNDEN + 1),
                    "abdeckung_90": abgedeckt.mean(0), "intervallbreite": breite.mean(0)})
kal["brier_12h_mit_lagemeldungen"] = np.where(gueltig, np.pad(brier_mit, (0, (~gueltig).sum()),
                                                                constant_values=np.nan), np.nan)
kal["brier_12h_nur_prior"] = np.where(gueltig, np.pad(brier_ohne, (0, (~gueltig).sum()),
                                                        constant_values=np.nan), np.nan)
for name_s, werte in (("log_score_12h_mit_lagemeldungen", log_mit), ("log_score_12h_nur_prior", log_ohne)):
    kal[name_s] = np.where(gueltig, np.pad(werte, (0, (~gueltig).sum()), constant_values=np.nan), np.nan)
kal["abdeckung_lo90"], kal["abdeckung_hi90"] = abd_lo, abd_hi
kal["grundrate_12h"] = grundrate_h
kal["brier_skill_je_stunde"] = bss_h
kal["abdeckung_90_fehlspezifiziert"] = abg_f.mean(0)
kal["brier_skill_gesamt"] = bss_gesamt
kal["brier_skill_gesamt_lo90"], kal["brier_skill_gesamt_hi90"] = bss_lo, bss_hi
kal["brier_skill_fehlspezifiziert"] = bss_f
kal["brier_skill_fehlspezifiziert_lo90"], kal["brier_skill_fehlspezifiziert_hi90"] = bss_f_lo, bss_f_hi
kal["tau"] = TAU
kal.to_csv(ERG / f"lagebild_kalibrierung{ENDUNG}.csv", index=False, float_format="%.4f")
TAU_TABELLE.assign(tau_ar1=TAU_AR1, rho=RHO, gewaehlt=TAU_TABELLE.tau == TAU).to_csv(
    ERG / f"lagebild_temperierung{ENDUNG}.csv", index=False, float_format="%.4f")
for tp in (6, 12, 24, 48):
    print(f"   nach {tp:2d} h: Abdeckung 90-%-Intervall {abgedeckt[:, tp].mean():.0%}, "
          f"mittlere Breite {breite[:, tp].mean():.2f}"
          + (f", Brier 12 h mit/ohne Lagemeldungen {brier_mit[tp]:.3f}/{brier_ohne[tp]:.3f}"
             if gueltig[tp] else ""))

fig, axs = plt.subplots(1, 5, figsize=(27, 4.8))
t = np.arange(STUNDEN + 1)
axs[0].fill_between(t, abd_lo * 100, abd_hi * 100, color="tab:blue", alpha=0.15,
                    label="90-%-Wilson-Intervall")
axs[0].plot(t, abgedeckt.mean(0) * 100, c="tab:blue", lw=2, label="Modell stimmt")
axs[0].plot(t, abg_f.mean(0) * 100, c="tab:purple", lw=1.3, ls="--",
            label="Fehlspezifikation (Supermarkt-Kapazität 80 %)")
axs[0].axhline(90, c="k", ls="--", lw=1, label="Soll: 90 %")
axs[0].set_ylim(0, 105)
axs[0].set_title("Abdeckung: wahres θ im 90-%-Intervall")
axs[0].set_ylabel("% der Läufe")
axs[0].legend(fontsize=8)
axs[1].plot(t, breite.mean(0), c="tab:blue", lw=2)
axs[1].set_title("mittlere Breite des 90-%-Intervalls (θ)")
axs[2].plot(t[gueltig], log_mit, c="tab:red", lw=2, label="mit Lagemeldungen")
axs[2].plot(t[gueltig], log_ohne, c="grey", lw=1.5, label="nur Prior")
axs[2].set_title(f"Log-Score der {H_K}-h-Vorhersage (kleiner = besser)\n"
                 f"BSS gesamt {bss_gesamt:.2f} [{bss_lo:.2f}; {bss_hi:.2f}] · fehlspez. {bss_f:.2f} "
                 f"[{bss_f_lo:.2f}; {bss_f_hi:.2f}]", fontsize=10)
axs[3].bar(t, np.nan_to_num(bss_h), color=np.where(np.nan_to_num(bss_h) >= 0, "tab:red", "grey"))
axs[3].axhline(0, c="k", lw=0.8)
axs[3].set_xlim(0, STUNDEN)
axs[3].set_title(f"Brier Skill Score je Stunde ({H_K}-h-Fenster)\nnur Stunden mit Grundrate "
                 f"5–95 % ({sinnvoll.sum()} von {gueltig.sum()})", fontsize=10)
axs[3].set_xlabel("Stunde seit Stromausfall")
axs[2].legend(fontsize=8)
for ax in axs[:3]:
    ax.set_xlabel("Stunde seit Stromausfall")
# Fünftes Feld: Wie wurde τ gewählt? (Abstimmungs-Läufe, nicht die Prüf-Läufe)
ax = axs[4]
ax.plot(TAU_TABELLE.tau, TAU_TABELLE.abdeckung_1_72h * 100, marker="o", ms=3, label="1–72 h")
ax.plot(TAU_TABELLE.tau, TAU_TABELLE.abdeckung_36_72h * 100, marker="o", ms=3, label="36–72 h")
ax.axhline(90, c="k", ls="--", lw=1)
ax.axvline(TAU, c="tab:red", lw=1.5, label=f"gewählt τ = {TAU:.2f}")
ax.axvline(TAU_AR1, c="grey", ls=":", lw=1.5, label=f"τ_AR1 = {TAU_AR1:.2f}")
ax.set(xlabel="Temperierung τ", ylabel="Abdeckung in %",
       title=f"Wahl von τ ({ABSTIMM_LAEUFE} eigene Abstimmungs-Läufe)")
ax.legend(fontsize=8)
fig.suptitle(f"Ehrliche Prüfung: {KALIBRIERUNG_LAEUFE} neue simulierte Lagen mit θ aus dem Prior, "
             f"geschätzte Temperierung τ = {TAU:.2f}")
fig.text(0.5, 0.005, HINWEIS, ha="center", fontsize=9, color="grey")
fig.tight_layout(rect=(0, 0.03, 1, 0.94))
fig.savefig(ERG / f"lagebild_kalibrierung{ENDUNG}.png", dpi=130)
plt.close(fig)

print(f"Fertig in {time.time() - START:.0f} s. Grafiken: ergebnisse/lagebild_*{ENDUNG}.png")
