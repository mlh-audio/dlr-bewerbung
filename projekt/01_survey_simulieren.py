"""
SCHRITT 1 – Befragung und Serious Game simulieren
=================================================

Im echten Projekt kämen diese Daten aus SoSci Survey / Unipark und aus den
Logfiles des Serious Games. Hier erzeugen wir sie künstlich – mit "wahren"
Parametern, die wir selbst festlegen. Vorteil: In Schritt 2 können wir prüfen,
ob die Auswertung diese Parameter wiederfindet (Parameter Recovery).
ALLE DATEN SIND SIMULIERT.

Wichtig: Parameter Recovery ist eine VERIFIKATION (rechnet der Schätzer richtig, wenn
das Modell stimmt?), keine VALIDIERUNG (beschreibt das Modell echte Menschen?). Für eine
Validierung braucht man echte Daten.

Szenario: großflächiger Stromausfall.

Theoretischer Rahmen (Quellen vor Veröffentlichung prüfen):
  - PMT, Protection Motivation Theory (Rogers 1975, 1983; Floyd, Prentice-Dunn & Rogers
    2000): Bedrohungseinschätzung (Schwere, Verwundbarkeit, minus maladaptive
    Belohnungen) und Bewältigungseinschätzung (Handlungswirksamkeit, Selbstwirksamkeit,
    minus Handlungskosten) -> adaptive oder maladaptive Reaktion; Furcht als Mediator.
  - PADM, Protective Action Decision Model (Lindell & Perry 2012): Hinweisreize und
    Warnungen über Kanäle -> empfangen, beachten, verstehen -> Wahrnehmung der Akteure
    (Vertrauen, Verantwortung) -> Informationssuche -> Entscheidung, mit situativen
    Förderern und Hindernissen (Auto, Bus, eingeschränkte Mobilität, Pflege, Stromgerät).
  Spaltennamen: verbindlich laut survey/variablen_pmt_padm.md.

SEIT REVIEW 2 (17.12.2026, Nachtrag 7 in ergebnisse/AENDERUNGEN_C.md):
  - Effekte wirken auf die LATENTEN Konstrukte, nicht auf beobachtete Skalenmittel.
    Die Items kommen aus einem Faktormodell mit unterschiedlichen Ladungen
    (kongenerisch), Messfehler, Ja-Sage-Stil (Akquieszenz) und einer gemeinsamen
    Methodenvarianz von Belohnungs- und Kosten-Items. Die letzten beiden kennt das
    Auswertungsmodell NICHT (bewusste Fehlspezifikation, wie im echten Leben).
  - Die Gesamtreaktion (adaptiv, informieren, abwarten, maladaptiv: horten/verdrängen)
    beeinflusst, WANN man losgeht (Reaktion = Kovariate im Hazardmodell). So sind
    Reaktions- und Handlungsmodell konsistent verkettet; "abwarten" senkt die Rate.
  - Furcht wirkt auf die Rate; Hinweisreize der Vignette (Warnung, Umweltreiz,
    Nachbarn) wirken auf die Reaktionswahl (Neubewertung der Lage).
  - Die Wirkung der Warnung hängt davon ab, wie sehr man Warnungen beachtet
    (Interaktion warnung × beachten_c). Damit ist die PADM-Zerlegung geschätzt.
  - Ohne Auto wird nie "tanken" gewählt.
  - Zusätzliche Personenvarianz je Vignette (Person × Vignette), die das Hazardmodell
    nicht modelliert (Fehlspezifikation; die Auswirkung zeigt die Recovery).
  - Neue Spalten in personen.csv (am Ende): verantwortung_behoerden (AK01_07, PADM
    Schutzverantwortung), info_suche_2, info_suche_3 (IS01_02/03; Infosuche = 3 Items).
  - Umweltreiz der Vignette (Methodik-Thread, Fassung Review 2): umwelt = 1 heißt
    "Die Tankstelle an der Ecke und viele Geschäfte in Ihrer Nähe haben wegen des
    Stromausfalls geschlossen."; umwelt = 0: "… haben trotz des Stromausfalls teilweise
    geöffnet (Notstrom)." Dunkelheit steht im gemeinsamen Text aller Vignetten.
  - Nachbarn: kumulativer Anteil seit Beginn ("schon losgegangen"), Stufen 0–75 %.

Zeitlogik: Die Kern-Vignetten fragen "IN DIESEM ZEITRAUM" (Intervalle 0–3, 3–12, 12–24,
24–48, 48–72 h). Daraus schätzt Schritt 2 eine Rate pro Stunde (diskretes Hazardmodell
mit cloglog-Link).

Erzeugt:
  daten/personen.csv         – eine Zeile pro befragter Person (Merkmale + Item-Antworten)
  daten/survey_long.csv      – Kern-Vignetten, eine Zeile pro Person × Vignette × Intervall
  daten/survey_vignetten.csv – Gesamtreaktion pro Vignette
  daten/game_long.csv        – Entscheidungs-Log aus dem Serious Game (eine Zeile pro Stunde),
                               seit Review 2 mit Spalten reaktion, reaktion_detail
  daten/wahre_parameter.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
DATEN = Path(__file__).parent / "daten"
DATEN.mkdir(exist_ok=True)

N_PERSONEN = 800
N_VIGNETTEN = 3                         # jede Person beantwortet 3 Kern-Vignetten

# Intervalle der Kern-Vignette: Ende (Spalte "stunde") und Länge
INTERVALL_ENDE = [3, 12, 24, 48, 72]
INTERVALL_LAENGE = [3, 9, 12, 24, 24]

# Vignettenuniversum: 4 Warnkanäle × 2 Umweltreize × 4 Nachbar-Anteile = 32 Typen
WARNKANAELE = ["keine", "app", "sirene", "nachbar"]
NACHBARN = [0.0, 0.25, 0.5, 0.75]       # "So viele Ihrer Nachbarn sind schon losgegangen"

AKTIONEN = ["einkaufen", "tanken", "apotheke_arzt", "anlaufstelle", "gebiet_verlassen"]
ANTEIL_ANDERES = 0.05    # Antwortoption "aus einem anderen Grund" (geht nicht ins MNL)

REAKTIONEN = ["adaptiv", "informieren", "abwarten", "maladaptiv"]

# ---------------------------------------------------------------------------
# "Wahre" Parameter. Im echten Leben unbekannt – genau die will man schätzen.
# ALLE Werte sind gesetzt (plausible Richtung, Größe frei gewählt).
# Die PMT-Indizes bedrohung/bewaeltigung haben SD 1 (latent); *_c-Größen sind latente
# Werte auf der 1–5-Skala minus 3.
# ---------------------------------------------------------------------------
WAHR = {
    # Diskretes Hazardmodell: Rate, PRO STUNDE die Wohnung zu verlassen (cloglog-Link):
    #     P(losgehen in Stunde h) = 1 − exp(−exp(eta_h))
    "link": "cloglog",
    "handeln": {
        "Intercept": -6.1,
        "log_stunde": 0.7,            # je länger der Ausfall, desto eher (PADM: Dauer als Reiz)
        "nachbarn": 2.5,              # sozialer Hinweisreiz: Anteil Nachbarn, die schon los sind
        # PADM-Hinweisreize der Vignette (Referenz: keine Warnung)
        "warnkanal_app": 0.6,         # offizielle Textwarnung (App): klar, was zu tun ist
        "warnkanal_sirene": 0.4,      # Sirene alarmiert, sagt aber nicht, was zu tun ist
        "warnkanal_nachbar": 0.5,     # Nachbar erzählt es: weniger offiziell, aber persönlich
        # PADM Beachten: Wer Warnungen eher beachtet, reagiert stärker auf sie
        # (je Skalenpunkt beachten_c, nur wenn eine Warnung da ist)
        "warnung_x_beachten": 0.4,
        "umwelt": 0.5,                # Umweltreiz: Tankstelle und viele Geschäfte geschlossen
        # PMT: Bewertung (latente Indizes, SD 1) und Furcht
        # Seit Nachtrag 10 (Annahmen-Register, Punkt 8): Bewältigung wirkt stärker als
        # Bedrohung, wie in den PMT-Meta-Analysen (Floyd, Prentice-Dunn & Rogers 2000;
        # Milne, Sheeran & Orbell 2000; DOIs geprüft, Effektgrößen dort nachlesen).
        # Vorher umgekehrt (0,35 / 0,15) ohne Begründung.
        "bedrohung": 0.20,
        "bewaeltigung": 0.35,
        "bedrohung_x_bewaeltigung": 0.15,   # Bedrohung wirkt stärker, wenn man sich das Handeln zutraut
        "furcht_c": 0.2,              # Furcht treibt zusätzlich zum Handeln (Review 2: wirkte vorher nicht)
        # PADM: Wahrnehmung der Akteure
        "vertrauen_behoerden_c": 0.1,
        # Bedarf und Förderer/Hindernisse
        "vorrat_tage": -0.25,         # Vorrat ZU BEGINN (konstant; das Schrumpfen steckt in log_stunde)
        "kinder": 0.3,
        "mobil_eingeschraenkt": -0.6,
        "pflege": -0.3,
        "strom_geraet": 0.8,
        # Gesamtreaktion in dieser Situation (Referenz adaptiv): konsistente Verkettung
        "reaktion_informieren": -0.3,   # erst informieren, dann handeln
        "reaktion_abwarten": -0.8,      # abwarten senkt die Rate deutlich
        "reaktion_horten": 0.6,         # Panik-/Mehrfachkäufe: geht früher und öfter los
        "reaktion_verdraengen": -1.0,   # Verdrängen: bleibt zu Hause, bis es nicht mehr geht
        # Reihenfolge der Vignette im Fragebogen (Ermüdung/Übung); wahr: kein Effekt
        "slot_2": 0.0,
        "slot_3": 0.0,
    },
    "sd_person": 0.8,                 # Streuung zwischen Personen (Random Intercept)
    "sd_person_vignette": 0.3,        # Streuung je Person × Vignette (NICHT im Schätzmodell)
    "game_verschiebung": 0.6,         # im Spiel handeln Leute FRÜHER als sie im Survey angeben

    # Multinomiales Logit: Welches Ziel? (Referenz = einkaufen). Tanken gibt es nur mit
    # Auto (Verfügbarkeit), darum hat tanken keinen Auto-Koeffizienten.
    # PADM: Wahrnehmung der Schutzhandlungen/Akteure in der Zielwahl:
    #   vertrauen_hilfsorg_c -> eher zur Anlaufstelle (THW, Hilfsorganisationen). Das Vertrauen
    #   liegt im Mittel bei 3,9 (also +0,9 über der Skalenmitte); der Intercept der Anlaufstelle
    #   ist darum −4,45 statt −4,0, damit der mittlere Anteil wie vorher bleibt.
    #   kosten_c (Handlungskosten) -> seltener das Gebiet verlassen
    "aktion": {
        "tanken":           {"Intercept": 0.0, "kinder": 0.0, "alter_10": 0.0, "log_stunde": 0.0,
                             "medikamente": 0.0, "heizung_ohne_strom": 0.0,
                             "vertrauen_hilfsorg_c": 0.0, "kosten_c": 0.0},
        "apotheke_arzt":    {"Intercept": -2.5, "auto": 0.0, "kinder": 0.2, "alter_10": 0.3, "log_stunde": 0.0,
                             "medikamente": 1.2, "heizung_ohne_strom": 0.0,
                             "vertrauen_hilfsorg_c": 0.0, "kosten_c": 0.0},
        "anlaufstelle":     {"Intercept": -4.45, "auto": -0.3, "kinder": 0.3, "alter_10": 0.1, "log_stunde": 0.5,
                             "medikamente": 0.4, "heizung_ohne_strom": -1.0,
                             "vertrauen_hilfsorg_c": 0.5, "kosten_c": 0.0},
        "gebiet_verlassen": {"Intercept": -5.0, "auto": 1.2, "kinder": 0.4, "alter_10": -0.2, "log_stunde": 0.7,
                             "medikamente": 0.0, "heizung_ohne_strom": -0.8,
                             "vertrauen_hilfsorg_c": 0.0, "kosten_c": -0.5},
    },
    "verfuegbarkeit": {"tanken": "auto"},     # Ziel nur wählbar, wenn diese Spalte = 1

    # Gesamtreaktion pro Situation: multinomiales Logit, Referenz = adaptiv.
    # Die Hinweisreize (warnung, umwelt, nachbarn) gehen hier ein: Neubewertung der Lage.
    #   abwarten    – geringe Bedrohung; seltener mit Warnung/Umweltreiz/Nachbarn; häufiger,
    #                 wer die Verantwortung bei den Behörden sieht (PADM)
    #   informieren – Neigung zur Informationssuche, wenig Behördenvertrauen, aber Vertrauen
    #                 in Medien (dort sucht man)
    #   maladaptiv  – hohe Bedrohung bei NIEDRIGER Bewältigung; Furcht und viele Nachbarn
    #                 unterwegs verstärken das
    "reaktion": {
        "informieren": {"Intercept": -0.4, "bedrohung": 0.0,  "bewaeltigung": -0.3, "bedrohung_x_bewaeltigung": 0.0,
                        "furcht_c": 0.1, "vertrauen_behoerden_c": -0.4, "info_suche_c": 0.6,
                        "vertrauen_medien_c": 0.3, "verantwortung_behoerden_c": 0.0,
                        "warnung": 0.3, "umwelt": 0.0, "nachbarn": 0.0},
        "abwarten":    {"Intercept": 0.5,  "bedrohung": -0.9, "bewaeltigung": 0.2,  "bedrohung_x_bewaeltigung": 0.0,
                        "furcht_c": -0.2, "vertrauen_behoerden_c": 0.0, "info_suche_c": -0.2,
                        "vertrauen_medien_c": 0.0, "verantwortung_behoerden_c": 0.4,
                        "warnung": -0.6, "umwelt": -0.3, "nachbarn": -0.8},
        "maladaptiv":  {"Intercept": -1.8, "bedrohung": 0.3,  "bewaeltigung": -0.9, "bedrohung_x_bewaeltigung": -0.4,
                        "furcht_c": 0.5, "vertrauen_behoerden_c": -0.3, "info_suche_c": 0.0,
                        "vertrauen_medien_c": 0.0, "verantwortung_behoerden_c": 0.0,
                        "warnung": 0.2, "umwelt": 0.3, "nachbarn": 0.6},
    },
    "reaktion_detail": {"horten": 0.55},  # wenn maladaptiv: Anteil horten, Rest verdrängen

    # PADM-Kette, latente Beziehung (Skalenpunkte): Beachten und Verstehen hängen vom
    # (latenten) Vertrauen in Behörden ab.
    "padm_latent": {
        "beachten":  {"Intercept": 3.5, "vertrauen_behoerden_c": 0.5},
        "verstehen": {"Intercept": 3.4, "vertrauen_behoerden_c": 0.3},
    },
    # Messmodell (für die Simulation der Items; die Auswertung kennt es nicht)
    "messmodell": {"ladungen_3": [1.15, 1.0, 0.85], "rauschen_3": 0.6, "rauschen_2": 0.5,
                   "akquieszenz_sd": 0.2, "methodenfaktor_belohn_kosten_sd": 0.3,
                   "verantwortung_rauschen": 0.6},
}


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def z(x):
    return (x - x.mean()) / x.std(ddof=1)


def ja(p, rng):
    """0/1 mit Wahrscheinlichkeit p (p darf ein Vektor sein)."""
    return (rng.random(np.shape(p)) < p).astype(int)


# ---------------------------------------------------------------------------
# 1) Personen – soziodemografische Merkmale und Bedarf
# ---------------------------------------------------------------------------
alter = np.clip(RNG.normal(48, 17, N_PERSONEN), 18, 88).round().astype(int)
kinder = (RNG.random(N_PERSONEN) < np.where((alter > 25) & (alter < 50), 0.45, 0.1)).astype(int)
auto = (RNG.random(N_PERSONEN) < 0.75).astype(int)
erfahrung = (RNG.random(N_PERSONEN) < 0.2).astype(int)     # schon mal >24 h Stromausfall erlebt
vorrat_tage = np.clip(RNG.gamma(2, 1.5, N_PERSONEN), 0, 21).round(1)
# Seit Nachtrag 10 (Annahmen-Register, Punkt 10): dickerer rechter Rand. Ein Teil der
# Haushalte sorgt gut vor: 15 % haben 7–14 Tage. Anhaltspunkt: BBK-Erhebung 2016, zitiert in
# Bundestag Drs. 20/3009 (16,6 % mit Vorrat für zwei Wochen; Original prüfen). Eigener
# Zufallsgenerator, damit alle übrigen Ziehungen gleich bleiben.
R_VORRAT = np.random.default_rng(2028)
vorsorger = R_VORRAT.random(N_PERSONEN) < 0.15
vorrat_tage = np.where(vorsorger, R_VORRAT.uniform(7, 14, N_PERSONEN).round(1), vorrat_tage)
RNG_NEU = np.random.default_rng(4242)
medikamente = (RNG_NEU.random(N_PERSONEN) < np.clip(0.15 + 0.009 * (alter - 18), 0, 0.6)).astype(int)
heizung_ohne_strom = (RNG_NEU.random(N_PERSONEN) < 0.25).astype(int)

R = np.random.default_rng(2026)
alt = alter - 45                                    # Alter zentriert (für die Kanäle)

# --- Förderer und Hindernisse (PADM: situative Faktoren). Alle Verteilungen sind Annahmen.
mobil_eingeschraenkt = ja(np.clip(0.02 + 0.006 * np.maximum(alter - 50, 0), 0, 0.4), R)
bus = ja(np.where(auto == 1, 0.2, 0.6), R)          # Bus/Bahn: ohne Auto häufiger
pflege = ja(np.full(N_PERSONEN, 0.12), R)
strom_geraet = ja(np.clip(0.005 + 0.0005 * (alter - 18), 0, 0.05), R)
medikamente_kuehl = medikamente * ja(np.full(N_PERSONEN, 0.15), R)     # z. B. Insulin

# ---------------------------------------------------------------------------
# 2) LATENTE Konstrukte (wahre Werte auf der 1–5-Skala). Niemand kennt sie; die
#    Befragung sieht nur die Items, die daraus mit Messfehler entstehen.
# ---------------------------------------------------------------------------
schwere_L = 3 + 0.4 * (alter > 65) + 0.3 * kinder + R.normal(0, 0.7, N_PERSONEN)
# Selbstwirksamkeit hängt mit den Vorräten zusammen (wer vorsorgt, traut sich mehr zu)
selbstw_L = (3.2 + 0.4 * erfahrung - 0.3 * (alter > 70) + 0.08 * (vorrat_tage - 3)
             + R.normal(0, 0.7, N_PERSONEN))
verwund_L = (2.8 + 0.5 * (alter > 65) + 0.4 * medikamente + 0.7 * strom_geraet
             + 0.3 * mobil_eingeschraenkt + R.normal(0, 0.7, N_PERSONEN))
belohn_L = 2.6 - 0.3 * (schwere_L - 3) + R.normal(0, 0.7, N_PERSONEN)
wirks_L = 3.5 + 0.3 * (selbstw_L - 3) + R.normal(0, 0.6, N_PERSONEN)
kosten_L = (2.7 + 0.3 * (alter > 70) + 0.3 * (1 - auto) + 0.4 * mobil_eingeschraenkt
            + R.normal(0, 0.7, N_PERSONEN))
furcht_L = (2.8 + 0.5 * (schwere_L - 3) + 0.4 * (verwund_L - 2.8) + R.normal(0, 0.6, N_PERSONEN))
# PADM: ein gemeinsamer Faktor "allgemeines Vertrauen" plus eigene Anteile
vertrauen_allg = R.normal(0, 0.6, N_PERSONEN)
vertrauen_beh_L = 3.2 + vertrauen_allg + R.normal(0, 0.4, N_PERSONEN)
vertrauen_hilf_L = 3.9 + 0.8 * vertrauen_allg + R.normal(0, 0.4, N_PERSONEN)
vertrauen_med_L = 2.8 + 0.6 * vertrauen_allg + R.normal(0, 0.5, N_PERSONEN)
# Verantwortung: Wer Behörden vertraut, sieht sie eher in der Pflicht
verantwortung_L = 3.3 + 0.4 * (vertrauen_beh_L - 3.2) + R.normal(0, 0.7, N_PERSONEN)
pl = WAHR["padm_latent"]
beachten_L = (pl["beachten"]["Intercept"] + pl["beachten"]["vertrauen_behoerden_c"] * (vertrauen_beh_L - 3)
              + R.normal(0, 0.6, N_PERSONEN))
verstehen_L = (pl["verstehen"]["Intercept"] + pl["verstehen"]["vertrauen_behoerden_c"] * (vertrauen_beh_L - 3)
               + R.normal(0, 0.6, N_PERSONEN))
info_suche_L = 3.0 - 0.4 * (vertrauen_beh_L - 3) + R.normal(0, 0.8, N_PERSONEN)

# ---------------------------------------------------------------------------
# 3) Items aus einem Faktormodell (Messmodell)
#    Item_j = Mittel + λ_j · (latent − Mittel) + Akquieszenz + [Methodenfaktor] + Fehler,
#    gerundet und auf 1–5 begrenzt. λ = 1,15 / 1,0 / 0,85 (kongenerisch: Omega ≠ Alpha).
#    Akquieszenz: manche stimmen allem etwas mehr zu (gleich für alle Items einer Person).
#    Methodenfaktor: Belohnungs- und Kosten-Items teilen ihre Formulierung ("ist mühsam",
#    "hat Vorteile") -> korrelierte Fehler über zwei Konstrukte hinweg.
# ---------------------------------------------------------------------------
MM = WAHR["messmodell"]
akq = R.normal(0, MM["akquieszenz_sd"], N_PERSONEN)
methode = R.normal(0, MM["methodenfaktor_belohn_kosten_sd"], N_PERSONEN)


def items(latent, rng, ladungen=MM["ladungen_3"], rauschen=MM["rauschen_3"], extra=0.0):
    m = latent.mean()
    roh = (m + np.outer(latent - m, ladungen) + akq[:, None] + np.broadcast_to(extra, latent.shape)[:, None]
           + rng.normal(0, rauschen, (len(latent), len(ladungen))))
    return np.clip(np.round(roh), 1, 5).astype(int)


RI = np.random.default_rng(99)          # eigener Generator für die Messfehler
item_werte = {
    "schwere": items(schwere_L, RI), "selbstw": items(selbstw_L, RI),
    "verwund": items(verwund_L, RI), "belohn": items(belohn_L, RI, extra=methode),
    "wirks": items(wirks_L, RI), "kosten": items(kosten_L, RI, extra=methode),
    "furcht": items(furcht_L, RI),
    "beachten": items(beachten_L, RI), "verstehen": items(verstehen_L, RI),
    "vertrauen_behoerden": items(vertrauen_beh_L, RI, [1, 1], MM["rauschen_2"]),
    "vertrauen_hilfsorg": items(vertrauen_hilf_L, RI, [1, 1], MM["rauschen_2"]),
    "vertrauen_medien": items(vertrauen_med_L, RI, [1, 1], MM["rauschen_2"]),
    "info_suche": items(info_suche_L, RI),
    "verantwortung": items(verantwortung_L, RI, [1.0], MM["verantwortung_rauschen"]),
}

# --- PADM: Warnkanäle (was man hat bzw. nutzt)
kanal_app = ja(sigmoid(0.6 - 0.06 * alt), R)
kanal_cb = ja(sigmoid(1.0 - 0.03 * alt), R)
kanal_radio = ja(sigmoid(0.2 + 0.03 * alt), R)
# Seit Nachtrag 11 (Marvins Entscheidung): im Mittel rund 25 %. Für Deutschland gibt es nur
# eine nicht repräsentative Umfrage mit ca. 22 % Batterie-/Kurbelradio (vergleich.org 10/2026);
# Spanien 2025 lag bei 49,6 % (CIS 3513) – das bleibt als Sensitivität (Regler batterieradio_anteil
# im ABM). Quellen: kontext/empirie_stromausfaelle.md, Abschnitte 1.5 und 5. Ältere und
# Erfahrene eher. (Gleiche Zufallszahlen wie vorher, nur das Niveau ist kleiner.)
kanal_batterieradio = ja(np.clip(0.05 + 0.15 * erfahrung + 0.004 * alt, 0.03, 0.6), R)
kanal_sirene = ja(np.full(N_PERSONEN, 0.5), R)
kanal_nachbarn = ja(sigmoid(0.4 + 0.02 * alt - 0.5 * pflege), R)
kanal_social = ja(sigmoid(0.3 - 0.07 * alt), R)
# Wo würde man Informationen suchen? (Mehrfachauswahl)
info_radio = ja(np.where((kanal_radio + kanal_batterieradio) > 0, 0.7, 0.25), R)
info_internet = ja(sigmoid(0.8 - 0.06 * alt), R)
info_nachbarn = ja(np.full(N_PERSONEN, 0.5), R)
info_anlaufstelle = ja(np.where(mobil_eingeschraenkt == 1, 0.05, 0.2), R)
info_aushang = ja(np.full(N_PERSONEN, 0.15), R)

# --- personen.csv in der bisherigen Spaltenreihenfolge, neue Spalten am Ende
personen = pd.DataFrame({
    "person": np.arange(N_PERSONEN),
    "alter": alter, "kinder": kinder, "auto": auto,
    "erfahrung": erfahrung, "vorrat_tage": vorrat_tage,
    "medikamente": medikamente, "heizung_ohne_strom": heizung_ohne_strom,
})
for i in range(3):
    personen[f"schwere_{i+1}"] = item_werte["schwere"][:, i]
    personen[f"selbstw_{i+1}"] = item_werte["selbstw"][:, i]
for name in ["verwund", "belohn", "wirks", "kosten", "furcht"]:
    for i in range(3):
        personen[f"{name}_{i+1}"] = item_werte[name][:, i]
for name, wert in [("kanal_app", kanal_app), ("kanal_cb", kanal_cb), ("kanal_radio", kanal_radio),
                   ("kanal_batterieradio", kanal_batterieradio), ("kanal_sirene", kanal_sirene),
                   ("kanal_nachbarn", kanal_nachbarn), ("kanal_social", kanal_social)]:
    personen[name] = wert
for name in ["beachten", "verstehen"]:
    for i in range(3):
        personen[f"{name}_{i+1}"] = item_werte[name][:, i]
for name in ["vertrauen_behoerden", "vertrauen_hilfsorg", "vertrauen_medien"]:
    for i in range(2):
        personen[f"{name}_{i+1}"] = item_werte[name][:, i]
personen["info_suche"] = item_werte["info_suche"][:, 0]
for name, wert in [("info_radio", info_radio), ("info_internet", info_internet),
                   ("info_nachbarn", info_nachbarn), ("info_anlaufstelle", info_anlaufstelle),
                   ("info_aushang", info_aushang), ("mobil_eingeschraenkt", mobil_eingeschraenkt),
                   ("bus", bus), ("pflege", pflege), ("strom_geraet", strom_geraet),
                   ("medikamente_kuehl", medikamente_kuehl)]:
    personen[name] = wert
# Neu seit Review 2 (Methodik-Thread): Verantwortung (1 Item), Infosuche Items 2 und 3
personen["verantwortung_behoerden"] = item_werte["verantwortung"][:, 0]

# --- BBK-Notfallvorsorge (seit 17.12.2026, Nachtrag 9; Namen wie im Fragebogen des
#     Methodik-Threads). Eigener Zufallsgenerator, damit alle früheren Spalten gleich bleiben.
#     Alle Verteilungen sind ANNAHMEN (simuliert).
R_BBK = np.random.default_rng(2027)
haushalt = R_BBK.choice([1, 2, 3, 4, 5], N_PERSONEN, p=[0.40, 0.33, 0.12, 0.10, 0.05])
haushalt = np.maximum(haushalt, 1 + 2 * kinder)                     # mit Kindern mind. 3 Personen
# Wasservorrat: meist kleiner als der Lebensmittelvorrat (vorrat_tage zählt nur Lebensmittel)
wasser_tage = np.clip(vorrat_tage * R_BBK.uniform(0.1, 0.9, N_PERSONEN), 0, 21).round(1)
wasser_liter = (wasser_tage * 2 * haushalt).round(0)                 # VO01: Liter im Haushalt
wasser_tage = np.clip(wasser_liter / (2 * haushalt), 0, 21).round(1)  # wie der Methodik-Thread
bargeld = R_BBK.choice([1, 2, 3, 4], N_PERSONEN, p=[0.30, 0.35, 0.20, 0.15])   # VO02 Stufen
bargeld_euro = np.array([25, 100, 225, 400])[bargeld - 1]            # Klassenmitten
# Stockwerk (MA12, Erdgeschoss = 0): etwa 45 % Ein-/Zweifamilienhaus (0–1), sonst Mehrfamilienhaus
stockwerk = np.where(R_BBK.random(N_PERSONEN) < 0.45, R_BBK.integers(0, 2, N_PERSONEN),
                     R_BBK.integers(0, 9, N_PERSONEN))
personen["haushalt"] = haushalt
personen["stockwerk"] = stockwerk
personen["wasser_liter"] = wasser_liter
personen["wasser_tage"] = wasser_tage
personen["bargeld"] = bargeld
personen["bargeld_euro"] = bargeld_euro
VORSORGE_P = {"licht": 0.8, "kerzen": 0.7, "powerbank": 0.5, "kocher": 0.3, "decken": 0.8,
              "hausapotheke": 0.7, "hygiene": 0.6, "telefonliste": 0.2, "wasserbehaelter": 0.25}
for name, p_v in VORSORGE_P.items():
    personen[f"vorsorge_{name}"] = ja(np.clip(p_v + 0.1 * erfahrung, 0, 1), R_BBK)
_med_tage = np.clip(R_BBK.gamma(2, 4, N_PERSONEN), 0, 60)        # gleiche Zufallszahlen wie vorher
# Seit Nachtrag 10c fragt der Fragebogen VO04 in Tagesklassen (Methodik-Thread): unter 3 Tage,
# 3–6 Tage, 7 Tage und mehr; im Datensatz stehen die Klassenmitten 1,5 / 4,5 / 10.
personen["medikamente_vorrat"] = np.where(medikamente == 1,
                                          np.select([_med_tage < 3, _med_tage < 7], [1.5, 4.5], 10.0), 0)

# --- Nachtrag 10c (Methodik-Thread): neue Survey-Spalten. Eigener Zufallsgenerator, damit alle
#     früheren Spalten gleich bleiben. Alle Verteilungen sind ANNAHMEN (simuliert).
R_N10 = np.random.default_rng(2029)
# WK01_08 Autoradio: fast jedes Auto hat eines (eigene Annahme 90 %); ohne Auto keines
personen["kanal_autoradio"] = np.where(auto == 1, ja(np.full(N_PERSONEN, 0.9), R_N10), 0)
# AS01 "Kennen Sie die KAT-Leuchttürme / Notfall-Anlaufstellen?": eigene Annahme ≈ 25 %,
# mit Erfahrung häufiger (Berlin 2026: viele erfuhren erst während des Ausfalls davon, prüfen)
personen["kennt_anlaufstelle"] = ja(np.clip(0.2 + 0.1 * erfahrung, 0.05, 0.6), R_N10)
# BBK-Index (0–1): Mittel aus Wasser (10 Tage = 1), Lebensmitteln (10 Tage = 1) und dem
# Anteil der 11 Ausstattungspunkte (9 vorsorge_* + Batterieradio + Warn-App)
ausstattung = personen[[f"vorsorge_{k}" for k in VORSORGE_P] + ["kanal_batterieradio", "kanal_app"]].mean(1)
personen["bbk_index"] = ((np.minimum(wasser_tage / 10, 1) + np.minimum(vorrat_tage / 10, 1)
                          + ausstattung) / 3).round(3)
personen["info_suche_2"] = item_werte["info_suche"][:, 1]
personen["info_suche_3"] = item_werte["info_suche"][:, 2]

# ---------------------------------------------------------------------------
# 4) Latente Prädiktoren für die "wahren" Modelle
#    PMT-Indizes wie in skalen.py, aber aus den LATENTEN Werten:
#      bedrohung    = z( z(Schwere) + z(Verwundbarkeit) − z(Belohnungen) )
#      bewaeltigung = z( z(Wirksamkeit) + z(Selbstwirksamkeit) − z(Kosten) )
# ---------------------------------------------------------------------------
L = {
    "bedrohung": z(z(schwere_L) + z(verwund_L) - z(belohn_L)),
    "bewaeltigung": z(z(wirks_L) + z(selbstw_L) - z(kosten_L)),
    "furcht_c": furcht_L - 3, "vertrauen_behoerden_c": vertrauen_beh_L - 3,
    "vertrauen_hilfsorg_c": vertrauen_hilf_L - 3, "vertrauen_medien_c": vertrauen_med_L - 3,
    "verantwortung_behoerden_c": verantwortung_L - 3, "info_suche_c": info_suche_L - 3,
    "beachten_c": beachten_L - 3, "kosten_c": kosten_L - 3,
}
L["bedrohung_x_bewaeltigung"] = L["bedrohung"] * L["bewaeltigung"]
u_person = R.normal(0, WAHR["sd_person"], N_PERSONEN)
X_PERSON = {"vorrat_tage": vorrat_tage, "kinder": kinder, "mobil_eingeschraenkt": mobil_eingeschraenkt,
            "pflege": pflege, "strom_geraet": strom_geraet, "auto": auto, "alter_10": alter / 10,
            "medikamente": medikamente, "heizung_ohne_strom": heizung_ohne_strom, **L}


def eta_person(p):
    """Personenteil des linearen Prädiktors (alles, was nicht von der Situation abhängt)."""
    b = WAHR["handeln"]
    return (b["Intercept"] + u_person[p]
            + sum(b[k] * X_PERSON[k][p] for k in
                  ["bedrohung", "bewaeltigung", "bedrohung_x_bewaeltigung", "furcht_c",
                   "vertrauen_behoerden_c", "vorrat_tage", "kinder", "mobil_eingeschraenkt",
                   "pflege", "strom_geraet"]))


def eta_situation(p, warnkanal, umwelt, nachbarn, reaktion, detail, slot=1):
    """Situationsteil ohne die Dauer (die steckt in der Summe über die Stunden)."""
    b = WAHR["handeln"]
    w = {"keine": 0.0, "app": b["warnkanal_app"], "sirene": b["warnkanal_sirene"],
         "nachbar": b["warnkanal_nachbar"]}[warnkanal]
    if warnkanal != "keine":
        w += b["warnung_x_beachten"] * L["beachten_c"][p]
    r = {"adaptiv": 0.0, "informieren": b["reaktion_informieren"], "abwarten": b["reaktion_abwarten"],
         "maladaptiv": b["reaktion_horten"] if detail == "horten" else b["reaktion_verdraengen"]}[reaktion]
    s = b["slot_2"] * (slot == 2) + b["slot_3"] * (slot == 3)
    return w + b["umwelt"] * umwelt + b["nachbarn"] * nachbarn + r + s


def p_intervall(eta_statisch, von, bis):
    """P(mindestens einmal losgehen in den Stunden von+1 … bis): 1 − exp(−Σ_h exp(...))."""
    h = np.arange(von + 1, bis + 1)
    summe = np.sum(h ** WAHR["handeln"]["log_stunde"])
    return 1 - np.exp(-np.exp(eta_statisch) * summe)


def ziehe_aktion(p, stunde, rng):
    """Ziel per multinomialem Logit; tanken nur mit Auto (sonst Nutzen −∞)."""
    if rng.random() < ANTEIL_ANDERES:
        return "anderes"
    x = {k: X_PERSON[k][p] for k in X_PERSON}
    x["log_stunde"] = np.log(stunde)
    nutzen = [0.0]  # einkaufen = Referenz
    for a in AKTIONEN[1:]:
        k = WAHR["aktion"][a]
        u = k["Intercept"] + sum(v * x[m] for m, v in k.items() if m != "Intercept")
        if a in WAHR["verfuegbarkeit"] and x[WAHR["verfuegbarkeit"][a]] != 1:
            u = -np.inf
        nutzen.append(u)
    nutzen = np.array(nutzen)
    w = np.exp(nutzen - nutzen.max())
    return rng.choice(AKTIONEN, p=w / w.sum())


def ziehe_reaktion(p, warnung, umwelt, nachbarn, rng):
    """Gesamtreaktion in der Situation (multinomiales Logit, Referenz adaptiv)."""
    x = {"Intercept": 1.0, "warnung": warnung, "umwelt": umwelt, "nachbarn": nachbarn}
    for k in ["bedrohung", "bewaeltigung", "bedrohung_x_bewaeltigung", "furcht_c",
              "vertrauen_behoerden_c", "info_suche_c", "vertrauen_medien_c", "verantwortung_behoerden_c"]:
        x[k] = L[k][p]
    nutzen = [0.0] + [sum(v * x[k] for k, v in WAHR["reaktion"][r].items()) for r in REAKTIONEN[1:]]
    w = np.exp(np.array(nutzen) - max(nutzen))
    r = rng.choice(REAKTIONEN, p=w / w.sum())
    detail = ""
    if r == "maladaptiv":
        detail = "horten" if rng.random() < WAHR["reaktion_detail"]["horten"] else "verdraengen"
    return r, detail


# ---------------------------------------------------------------------------
# 5) Kern-Vignetten (Teil 3 des Fragebogens)
#    "Der Strom ist weg, es ist dunkel. {Warnung über Kanal}. {Umweltreiz: Geschäfte und
#     Tankstelle geschlossen / teilweise geöffnet}. Etwa {nachbarn} Ihrer Nachbarn sind
#     schon losgegangen. Würden Sie IN DIESEM ZEITRAUM Ihre Wohnung verlassen, um sich zu
#     versorgen? Wenn ja: wohin zuerst?" + "Was beschreibt Ihre Reaktion insgesamt am besten?"
#    Die Gesamtreaktion beschreibt, WIE man mit der Situation umgeht; sie beeinflusst in
#    der Simulation, wann man losgeht (konsistente Verkettung, Review 2 K4).
# ---------------------------------------------------------------------------
RV = np.random.default_rng(7)
zeilen, vignetten = [], []
for p in range(N_PERSONEN):
    typen = RV.choice(np.arange(1, 33), N_VIGNETTEN, replace=False)
    for v, typ in enumerate(typen):
        warnkanal = WARNKANAELE[(typ - 1) // 8]
        umwelt = ((typ - 1) // 4) % 2
        nachbarn = NACHBARN[(typ - 1) % 4]
        warnung = int(warnkanal != "keine")
        r, detail = ziehe_reaktion(p, warnung, umwelt, nachbarn, RV)
        eta_s = (eta_person(p) + eta_situation(p, warnkanal, umwelt, nachbarn, r, detail, v + 1)
                 + RV.normal(0, WAHR["sd_person_vignette"]))
        von = 0
        for ende, laenge in zip(INTERVALL_ENDE, INTERVALL_LAENGE):
            handeln = int(RV.random() < p_intervall(eta_s, von, ende))
            zeilen.append({
                "person": p, "vignette": v, "slot": v + 1, "typ": int(typ),
                "stunde": ende, "intervall_h": laenge, "warnkanal": warnkanal,
                "warnung": warnung, "umwelt": umwelt, "nachbarn": nachbarn,
                "handeln": handeln, "aktion": ziehe_aktion(p, ende, RV) if handeln else "",
            })
            von = ende
        vignetten.append({"person": p, "vignette": v, "slot": v + 1, "typ": int(typ),
                          "warnkanal": warnkanal, "warnung": warnung, "umwelt": umwelt,
                          "nachbarn": nachbarn, "reaktion": r, "reaktion_detail": detail})
survey = pd.DataFrame(zeilen)
survey_vignetten = pd.DataFrame(vignetten)

# ---------------------------------------------------------------------------
# 6) Serious Game: jede Person spielt einen 72-h-Stromausfall Stunde für Stunde.
#    Logfile: eine Zeile pro Entscheidungsmoment, bis die Person handelt.
#    Nachbar-Avatare gehen nach und nach los (kumulativ, höchstens 75 %); ab Stunde 12
#    kommt eine Textwarnung (wie "app"). Seit Review 2 fragt das Spiel nach der Warnung
#    einmal die Gesamtreaktion ab (Spalten reaktion, reaktion_detail; Wunsch an Paket A).
#    Hier wird sie mit der Lage zur Warnstunde gezogen (Warnung ja, Umweltreiz nein,
#    12/96 Nachbarn) und gilt für das ganze Spiel.
# ---------------------------------------------------------------------------
RG = np.random.default_rng(8)
zeilen = []
for p in range(N_PERSONEN):
    r, detail = ziehe_reaktion(p, 1, 0, 12 / 96, RG)
    for h in range(1, 73):
        warnung = int(h >= 12)
        nachbarn = min(0.75, h / 96)
        eta = (eta_person(p) + eta_situation(p, "app" if warnung else "keine", 0, nachbarn, r, detail)
               + WAHR["game_verschiebung"])
        prob = p_intervall(eta, h - 1, h)       # genau eine Stunde
        handeln = int(RG.random() < prob)
        aktion = ""
        if handeln:
            aktion = ziehe_aktion(p, h, RG)
            while aktion == "anderes":          # im Spiel gibt es diese Option nicht
                aktion = ziehe_aktion(p, h, RG)
        zeilen.append({
            "person": p, "stunde": h, "warnung": warnung, "nachbarn": round(nachbarn, 3),
            "handeln": handeln, "aktion": aktion,
            "reaktionszeit_s": round(float(RG.lognormal(1.5, 0.5)), 2),
            "reaktion": r, "reaktion_detail": detail,
        })
        if handeln:
            break
game = pd.DataFrame(zeilen)

personen.to_csv(DATEN / "personen.csv", index=False)
survey.to_csv(DATEN / "survey_long.csv", index=False)
survey_vignetten.to_csv(DATEN / "survey_vignetten.csv", index=False)
game.to_csv(DATEN / "game_long.csv", index=False)
(DATEN / "wahre_parameter.json").write_text(json.dumps(WAHR, indent=2, ensure_ascii=False))

print(f"{N_PERSONEN} Personen, {len(survey)} Intervall-Antworten, {len(game)} Spielentscheidungen")
erstes = survey.groupby(["person", "vignette"]).handeln.max()
print(f"Vignetten, in denen man innerhalb von 72 h losgeht: {erstes.mean():.1%}")
print("Anteil 'würde in diesem Zeitraum losgehen' je Intervall:",
      survey.groupby("stunde").handeln.mean().round(3).to_dict())
print("Gesamtreaktion:", survey_vignetten.reaktion.value_counts(normalize=True).round(3).to_dict())
tank_ohne = survey[(survey.aktion == "tanken")].merge(personen[["person", "auto"]], on="person")
print(f"Tanken ohne Auto (muss 0 sein): {int((tank_ohne.auto == 0).sum())}")
print(f"Personen, die im Spiel innerhalb von 72 h losgehen: {game.groupby('person').handeln.max().mean():.1%}")
print("Gespeichert in", DATEN, "– alle Daten simuliert")
