"""
SoSci-Datenexport -> echte Daten im Format der Pipeline (survey/export/*_echt.csv)
================================================================================

Wozu?
  Bisher arbeitet die Pipeline nur mit simulierten Befragten (daten/*.csv aus
  01_survey_simulieren.py). Sobald echte Antworten aus SoSci Survey vorliegen, bringt
  dieses Skript sie in GENAU dieselben Formate, damit 02_auswertung.py sie wie die
  simulierten Daten lesen kann:

    survey/export/personen_echt.csv          wie daten/personen.csv (+ neue Spalten, + teilnahmecode)
    survey/export/survey_long_echt.csv       wie daten/survey_long.csv (15 Zeilen je Person)
    survey/export/survey_vignetten_echt.csv  wie daten/survey_vignetten.csv (3 Zeilen je Person)
    survey/export/compound_echt.csv          Format laut survey/variablen_pmt_padm.md, Abschnitt 4
    survey/export/qualitaet_echt.csv         je Fall: Ausschlussgrund und Qualitätsmarkierungen
    survey/export/ausschluesse.md            Flussdiagramm: wie viele Fälle an welcher Stufe wegfallen

  Echte und simulierte Daten gehören NIE in dieselbe Schätzung (Review 2, W2): Die Dateien
  heißen deshalb *_echt und liegen getrennt von daten/. Den Schalter „nur echt“ baut 02.

Aufruf:
  .venv/bin/python survey/export_sosci.py <SoSci-Datei.csv>      # echter Export
  .venv/bin/python survey/export_sosci.py --test                 # Selbsttest mit Kunstdaten
  Optionen:
    --alle         nur EI01 ausschließen (Sensitivitätsanalyse ohne Qualitätsausschlüsse)
    --rsi=2.0      Grenzwert für den Relative Speed Index (Standard 2,0, siehe unten)

Welchen Export aus SoSci?
  „Erhobene Daten -> Daten herunterladen -> CSV“, Werte als Zahlen (nicht als Beschriftung),
  mit den Zusatzvariablen (FINISHED, TIME_SUM, TIME_RSI). Das Skript erkennt Trennzeichen
  (Tab, Semikolon, Komma) und Kodierung (UTF-8, UTF-16) selbst und überspringt eine zweite
  Kopfzeile mit Variablenbeschriftungen.

Kodierung (Quelle: survey/codebook.csv, Spalten pipeline_variable und werte):
  - Negative SoSci-Werte (−1, −9 usw.: nicht gezeigt, nicht beantwortet, „weiß nicht“) -> fehlend
  - Einfachauswahl ja/nein:   1 = ja -> 1, 2 = nein -> 0, 3 („keine Angabe“/„weiß nicht“) -> fehlend
  - Ja/Nein-Skalen (WK01, IQ01): 1 = ja -> 1, 2 = nein -> 0
  - Likert-Items: 1–5 unverändert
  - Textfelder heißen in SoSci <Kennung>_01 (z. B. MA01_01 = Alter)
  - vorrat_tage = MB03 (ohne Strom), sonst MB02; MB03 > MB02 ist unlogisch (ohne Strom kann der
    Vorrat nicht länger reichen) -> markiert und auf MB02 begrenzt; gekappt bei 21 Tagen
  - mobil_eingeschraenkt = 1, wenn MA09 = 2 oder 3 („mit Schwierigkeiten“ / „nein“)
  - Gesundheitsfragen (MB04, MB07, MB08) gibt es nur mit Einwilligung EI02 = 1, sonst fehlend
  - Zeiträume VH: SoSci 1–7 -> Code 0–6 (0 = zu Hause, 1–6 = Ziel); handeln = 1 bei Code 1–6

Ausschlüsse (vorab festgelegt, survey/fragebogen.md, Abschnitt „Datenqualität“), in dieser
Reihenfolge; jeder Fall zählt nur bei der ersten Stufe, an der er ausscheidet:
  1. keine Einwilligung (EI01 != 1)                  – immer, diese Daten dürfen nicht verwendet werden
  2. nicht beendet (FINISHED != 1)                   – Standard (mit --alle abschaltbar)
  3. ZS01 = 2 („nur umschauen“)                      – Standard
  4. ZE01 = 2 („nicht ernsthaft“)                    – Standard
  5. Aufmerksamkeitscheck AC01_01 != 2               – Standard (liegt VOR den Vignetten)
  6. zu schnell: TIME_RSI > Grenzwert                – Standard. Leiner (2019) schlägt den Relative
     Speed Index vor; 2,0 (doppelt so schnell wie typisch) ist hier der Standard. Den Grenzwert
     vor der Erhebung festlegen und präregistrieren (Wert in Leiner 2019 nachlesen: zu prüfen).
  Nur markiert (Sensitivitätsanalysen, kein Ausschluss):
  - Straightlining: Zahl der Likert-Seiten, auf denen alle Antworten gleich sind (Leiner 2019,
    Curran 2016). Weil die Items rotiert werden, ist die Längste-Folge-Variante (longstring) in
    Variablenreihenfolge nicht sinnvoll; „alle gleich je Seite“ hängt nicht von der Reihenfolge ab.
  - Gesamtzeit unter 40 % des Medians (TIME_SUM)
  - MB03 > MB02 (unlogische Vorratsangabe)
  - AC02 falsch beantwortet (Manipulationscheck) – bewusst KEIN Ausschluss, weil er NACH den
    Vignetten liegt (Post-treatment-Ausschluss, Aronow et al. 2019; Methodik-Review 3.5)

Teilnahmecode (Variable TC01_01):
  Prüfung mit game/teilnahmecode.py (Referenz von Thread A): 6 Zeichen, Prüfziffer mit
  Gewichten 1, 3, 5, 7, 9. Ungültige Codes und Codes, die mehrfach vorkommen, werden gemeldet
  und in der Ausgabe LEER gelassen. Bei doppelten Codes ist nicht entscheidbar, welche
  Spielsitzung zu welcher Person gehört; eine falsche Zuordnung wäre schlimmer als keine.

Person-IDs:
  Ab 1.000.000, damit echte Personen nie mit den simulierten (0 … 999) verwechselt werden.

Datenschutz:
  survey/export/ enthält echte (pseudonymisierte) Antworten. Der Ordner steht in .gitignore
  und darf nicht veröffentlicht werden.
"""
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "game"))
import teilnahmecode as tc   # noqa: E402  (Referenz für das Code-Format, game/teilnahmecode.py)

EXPORT = WURZEL / "survey" / "export"
DATEN = WURZEL / "daten"
ERSTE_ID = 1_000_000
VORRAT_KAPPE = 21
RSI_STANDARD = 2.0

# ---------------------------------------------------------------------------
# Personen: Zuordnung Pipeline-Spalte -> SoSci-Variable und Umkodierung
# ---------------------------------------------------------------------------
# Art der Umkodierung:
#   "zahl"   Zahl unverändert (negative Werte -> fehlend)
#   "likert" 1–5 unverändert, alles andere -> fehlend
#   "janein" 1 -> 1, 2 -> 0, sonst fehlend


def _likert(prefix, n):
    return {f"{prefix[0]}_{i}": (f"{prefix[1]}_{i:02d}", "likert") for i in range(1, n + 1)}


ZUORDNUNG = {
    "alter": ("MA01_01", "zahl"),
    "kinder": ("MA03", "janein"),
    "stockwerk": ("MA12_01", "zahl"),           # seit Nachtrag 8 in personen.csv (Wasser ab Stockwerk)
    "auto": ("MA04", "janein"),
    "erfahrung": ("MB01", "janein"),
    # vorrat_tage wird gesondert berechnet (MB03, sonst MB02)
    "medikamente": ("MB04", "janein"),
    "heizung_ohne_strom": ("MB06", "janein"),
    **_likert(("schwere", "SW01"), 3), **_likert(("selbstw", "SE01"), 3),
    **_likert(("verwund", "VU01"), 3), **_likert(("belohn", "BE01"), 3),
    **_likert(("wirks", "RE01"), 3), **_likert(("kosten", "RC01"), 3),
    **_likert(("furcht", "FU01"), 3),
    "kanal_app": ("WK01_01", "janein"), "kanal_cb": ("WK01_02", "janein"),
    "kanal_radio": ("WK01_03", "janein"), "kanal_batterieradio": ("WK01_04", "janein"),
    "kanal_sirene": ("WK01_05", "janein"), "kanal_nachbarn": ("WK01_06", "janein"),
    "kanal_social": ("WK01_07", "janein"),
    **_likert(("beachten", "BA01"), 3), **_likert(("verstehen", "VS01"), 3),
    "vertrauen_behoerden_1": ("AK01_01", "likert"), "vertrauen_behoerden_2": ("AK01_02", "likert"),
    "vertrauen_hilfsorg_1": ("AK01_03", "likert"), "vertrauen_hilfsorg_2": ("AK01_04", "likert"),
    "vertrauen_medien_1": ("AK01_05", "likert"), "vertrauen_medien_2": ("AK01_06", "likert"),
    "info_suche": ("IS01_01", "likert"),
    "info_radio": ("IQ01_01", "janein"), "info_internet": ("IQ01_02", "janein"),
    "info_nachbarn": ("IQ01_03", "janein"), "info_anlaufstelle": ("IQ01_04", "janein"),
    "info_aushang": ("IQ01_05", "janein"),
    # mobil_eingeschraenkt wird gesondert berechnet (MA09)
    "bus": ("MA10", "janein"),
    "pflege": ("MA11", "janein"),
    "strom_geraet": ("MB07", "janein"),
    "medikamente_kuehl": ("MB08", "janein"),
}
# Seit Review 2 neu im Fragebogen. Solange 01_survey_simulieren.py sie noch nicht erzeugt
# (also nicht in daten/personen.csv stehen), werden sie hinten angehängt, vor teilnahmecode.
NEUE_SPALTEN = {
    "verantwortung_behoerden": ("AK01_07", "likert"),
    "info_suche_2": ("IS01_02", "likert"),
    "info_suche_3": ("IS01_03", "likert"),
    "kanal_autoradio": ("WK01_08", "janein"),      # seit 17.12.2026 (Kettenprüfung B6)
}
# Akutfall NF01 (Codes 1–5, 6 = weiß nicht -> fehlend) und Kenntnis der Anlaufstelle AS01
AKUT_REAKTION = {1: "anlaufstelle", 2: "wache", 3: "nachbarn", 4: "klinik_selbst", 5: "zuhause_warten"}
# Soziales Netz und Nachbarschaftshilfe (seit 19.12.2026; survey/vorschlag_nachbarschaftshilfe.md)
NETZ_KLASSEN = {1: 0, 2: 1, 3: 2, 4: 3.5, 5: 6.5, 6: 10}     # „keine“ … „neun oder mehr“ -> Klassenmitte (10 gesetzt)
LSNS_ISOLIERT_UNTER = 12     # Grenzwert der Literatur; laut Lubben et al. (2006) noch nachzulesen
NACHSEHEN = {1: "kenne_niemanden", 2: "eher_nicht", 3: "erster_tag", 4: "spaeter"}
HILFE_SUCHE = {1: "haus", 2: "strasse", 3: "familie", 4: "freunde", 5: "anlaufstelle", 6: "niemand"}
HILFE_VORRAT_TAGE = {1: 1, 2: 3, 3: 7}                        # VT03: Variante in HB01


def zusatz_spalten(df, meldungen):
    """Spalten, die (noch) nicht in daten/personen.csv stehen müssen: Akutfall, Anlaufstelle
    und das Netz-Modul. Stehen sie dort, werden sie an ihrer Stelle gefüllt, sonst hinten angehängt."""
    z = pd.DataFrame(index=df.index)
    z["akut_reaktion"] = zahl(spalte(df, "NF01", meldungen)).map(AKUT_REAKTION)
    z["kennt_anlaufstelle"] = zahl(spalte(df, "AS01", meldungen)).map({1.0: 1, 2.0: 0, 3.0: 0})
    # OSSS-3: Codes wie im Original (1–4, 1–5, 1–5), Summe 3–14 nur bei drei Antworten
    for j in (1, 2, 3):
        z[f"osss_{j}"] = zahl(spalte(df, f"SU0{j}", meldungen)).where(lambda x: x >= 1)
    z["osss_summe"] = z[["osss_1", "osss_2", "osss_3"]].sum(axis=1, min_count=3)
    # LSNS-6: SoSci 1–6 -> 0–5, Summe 0–30 nur vollständig; isoliert = Summe < 12
    for j in range(1, 7):
        z[f"lsns_{j}"] = zahl(spalte(df, f"LN01_{j:02d}", meldungen)).where(lambda x: x.between(1, 6)) - 1
    z["lsns_summe"] = z[[f"lsns_{j}" for j in range(1, 7)]].sum(axis=1, min_count=6)
    z["lsns_isoliert"] = (z["lsns_summe"] < LSNS_ISOLIERT_UNTER).astype(float).where(z["lsns_summe"].notna())
    z["nachbarn_kontakte"] = zahl(spalte(df, "NZ01", meldungen)).map(NETZ_KLASSEN)
    z["verwandte_ausserhalb"] = umkodieren(spalte(df, "NZ02", meldungen), "janein")
    z["nachbar_chat"] = umkodieren(spalte(df, "NZ03", meldungen), "janein")
    z["hilfe_vorrat_tage"] = zahl(spalte(df, "VT03x01", meldungen)).map(HILFE_VORRAT_TAGE)
    z["hilfe_abgeben"] = zahl(spalte(df, "HB01", meldungen)).where(lambda x: x.between(1, 5))
    z["nachsehen"] = zahl(spalte(df, "HB02", meldungen)).map(NACHSEHEN)
    z["hilfe_suche"] = zahl(spalte(df, "HB03", meldungen)).map(HILFE_SUCHE)
    return z


GESUNDHEIT = ["medikamente", "strom_geraet", "medikamente_kuehl", "medikamente_vorrat"]   # nur mit EI02 = 1

# ---------------------------------------------------------------------------
# Vorsorge nach BBK-Checkliste (seit 17.12.2026, Rubrik VO). Namen mit Paket C abgestimmt.
# Quelle: BBK „Vorsorgen für Krisen und Katastrophen“ + „Checklisten zur Vorsorge“
# (www.bbk.bund.de/vorsorge): Ziel 10 Tage, Trinkwasser 2 Liter pro Person und Tag.
# ---------------------------------------------------------------------------
WASSER_LITER_PRO_PERSON_TAG = 2.0          # BBK-Checkliste
BBK_ZIEL_TAGE = 10                         # BBK: „möglichst zehn Tage“
BARGELD_EURO = {1: 25, 2: 100, 3: 225, 4: 400}   # Klassenmitten (4: „300 € oder mehr“, gesetzt)
VORSORGE_ITEMS = ["vorsorge_licht", "vorsorge_kerzen", "vorsorge_powerbank", "vorsorge_kocher",
                  "vorsorge_decken", "vorsorge_hausapotheke", "vorsorge_hygiene",
                  "vorsorge_telefonliste", "vorsorge_wasserbehaelter"]       # = VO03_01 … VO03_09
AUSSTATTUNG = VORSORGE_ITEMS + ["kanal_batterieradio", "kanal_app"]          # 11 Punkte im Index
# VO04 seit 17.12.2026 in Tagesklassen (B15); das ABM rechnet mit Tagen -> Klassenmitten
# (Klasse 3 „7 Tage oder länger“ = 10 Tage, gesetzt). Ohne Dauermedikation (MB04 = nein) = 0 Tage.
MEDIKAMENTE_TAGE = {1: 1.5, 2: 4.5, 3: 10.0}
BBK_SPALTEN = ["haushalt", "wasser_liter", "wasser_tage", "bargeld", "bargeld_euro",
               *VORSORGE_ITEMS, "medikamente_vorrat", "bbk_index"]


def vorsorge(df, vorrat, meldungen):
    """Spalten der BBK-Checkliste und der Vorsorge-Index.
    bbk_index (0–1) = Mittel aus drei gleich gewichteten Teilen:
      min(wasser_tage / 10, 1), min(vorrat_tage / 10, 1) und Anteil vorhandener Ausstattung
      (9 Checklisten-Items + Batterieradio WK01_04 + Warn-App WK01_01; mindestens 6 beantwortet).
    Gleichgewichtung ist eine Setzung (formativer Index, kein reflektives Messmodell)."""
    b = pd.DataFrame(index=df.index)
    b["haushalt"] = zahl(spalte(df, "MA02_01", meldungen)).where(lambda x: x >= 1)
    b["wasser_liter"] = zahl(spalte(df, "VO01_01", meldungen)).where(lambda x: x >= 0)
    b["wasser_tage"] = (b["wasser_liter"] / (WASSER_LITER_PRO_PERSON_TAG * b["haushalt"])).clip(upper=VORRAT_KAPPE).round(1)
    b["bargeld"] = zahl(spalte(df, "VO02", meldungen)).where(lambda x: x.between(1, 4))   # 5 = keine Angabe
    b["bargeld_euro"] = b["bargeld"].map(BARGELD_EURO)
    for j, c in enumerate(VORSORGE_ITEMS, start=1):
        b[c] = umkodieren(spalte(df, f"VO03_{j:02d}", meldungen), "janein")
    # VO04 nur gezeigt, wenn EI02 = 1 und MB04 = ja. MB04 = nein -> 0 Tage (wie im ABM),
    # sonst Klassenmitte; keine Angabe oder nicht gefragt -> fehlend
    tage = zahl(spalte(df, "VO04", meldungen)).map(MEDIKAMENTE_TAGE)
    keine_med = zahl(spalte(df, "MB04")) == 2
    b["medikamente_vorrat"] = tage.where(~keine_med, 0.0)
    ausst = pd.concat([b[VORSORGE_ITEMS],
                       umkodieren(spalte(df, "WK01_04"), "janein").rename("kanal_batterieradio"),
                       umkodieren(spalte(df, "WK01_01"), "janein").rename("kanal_app")], axis=1)
    anteil = ausst.mean(axis=1).where(ausst.notna().sum(axis=1) >= 6)
    teile = pd.concat([(b["wasser_tage"] / BBK_ZIEL_TAGE).clip(upper=1),
                       (vorrat / BBK_ZIEL_TAGE).clip(upper=1), anteil], axis=1)
    b["bbk_index"] = teile.mean(axis=1, skipna=False).round(3)
    return b

# Likert-Seiten für die Straightlining-Markierung (wie in sosci_fragen.SEITEN, ohne AC01)
LIKERT_SEITEN = {
    "PMT Bedrohung": ["SW01_01", "SW01_02", "SW01_03", "VU01_01", "VU01_02", "VU01_03",
                      "BE01_01", "BE01_02", "BE01_03", "FU01_01", "FU01_02", "FU01_03"],
    "PMT Bewältigung": ["RE01_01", "RE01_02", "RE01_03", "SE01_01", "SE01_02", "SE01_03",
                        "RC01_01", "RC01_02", "RC01_03"],
    "PADM Warnung": ["BA01_01", "BA01_02", "BA01_03", "VS01_01", "VS01_02", "VS01_03"],
    "PADM Akteure": [f"AK01_{i:02d}" for i in range(1, 8)] + ["IS01_01", "IS01_02", "IS01_03"],
}

# ---------------------------------------------------------------------------
# Vignetten: Faktoren und Codes (wie survey/variablen_pmt_padm.md)
# ---------------------------------------------------------------------------
WARNKANAL = ["keine", "app", "sirene", "nachbar"]
NACHBARN = [0.0, 0.25, 0.5, 0.75]
ZEITRAUM_ENDE = [3, 12, 24, 48, 72]
ZEITRAUM_LAENGE = [3, 9, 12, 24, 24]
AKTION = ["", "einkaufen", "tanken", "apotheke_arzt", "anlaufstelle", "gebiet_verlassen", "anderes"]
REAKTION = {1: ("adaptiv", ""), 2: ("informieren", ""), 3: ("abwarten", ""),
            4: ("maladaptiv", "horten"), 5: ("maladaptiv", "verdraengen")}
WARNWEG = {1: "handy", 2: "radio", 3: "nachbarn", 4: "lautsprecher", 5: "gar_nicht"}
ARZT_WEG = {1: "persoenlich_sofort", 2: "persoenlich_spaeter", 3: "abwarten", 4: "anders"}  # 5 weiß nicht -> leer


def vignettenfaktoren(typ):
    """Typ 1–32 -> (warnkanal, warnung, umwelt, nachbarn), wie im Fragebogen-PHP."""
    t = int(typ) - 1
    k = t // 8
    return WARNKANAL[k], int(k != 0), (t // 4) % 2, NACHBARN[t % 4]


# ---------------------------------------------------------------------------
# Einlesen und Hilfsfunktionen
# ---------------------------------------------------------------------------
def lies_sosci(pfad):
    """SoSci-CSV robust einlesen: Kodierung und Trennzeichen raten, Beschriftungszeile weg."""
    roh = Path(pfad).read_bytes()
    for kodierung in ("utf-8-sig", "utf-16", "cp1252"):
        try:
            text = roh.decode(kodierung)
            break
        except UnicodeDecodeError:
            continue
    erste_zeile = text.splitlines()[0]
    trenner = max(["\t", ";", ","], key=erste_zeile.count)
    df = pd.read_csv(io.StringIO(text), sep=trenner, dtype=str, keep_default_na=False)
    df.columns = [c.strip().strip('"') for c in df.columns]
    # Zweite Kopfzeile (Variablenbeschriftungen)? Dann ist CASE dort keine Zahl.
    if len(df) and not str(df.iloc[0].get("CASE", "0")).strip().isdigit():
        df = df.iloc[1:].reset_index(drop=True)
    return df


def zahl(serie):
    """Text -> Zahl; Dezimalkomma erlaubt; leer und negative Codes -> fehlend."""
    x = pd.to_numeric(serie.astype(str).str.strip().str.replace(",", ".", regex=False), errors="coerce")
    return x.where(x >= 0)


def umkodieren(serie, art):
    x = zahl(serie)
    if art == "likert":
        return x.where(x.between(1, 5))
    if art == "janein":
        return x.map({1.0: 1, 2.0: 0})      # 3 = keine Angabe / weiß nicht -> fehlend
    return x


def spalte(df, name, meldungen=None):
    """SoSci-Spalte als Text; fehlt sie im Export, eine leere Spalte (und eine Meldung)."""
    if name not in df.columns:
        if meldungen is not None:
            meldungen.append(f"Spalte {name} fehlt im Export -> alles fehlend")
        return pd.Series("", index=df.index)
    return df[name]


# ---------------------------------------------------------------------------
# Teilnahmecodes prüfen
# ---------------------------------------------------------------------------
def pruefe_codes(codes, faelle):
    """Gibt (bereinigte Codes, Liste von Meldungen) zurück. Ungültig/doppelt -> leer.
    faelle = SoSci-Fallnummern (CASE), damit sich gemeldete Fälle in SoSci finden lassen."""
    norm = codes.fillna("").astype(str).map(tc.normalisieren)
    meldungen = []
    gueltig = norm.map(lambda c: c != "" and tc.ist_gueltig(c))
    for i in norm.index[(norm != "") & ~gueltig]:
        meldungen.append(f"UNGÜLTIG  CASE {faelle[i]}: '{norm[i]}' ({tc.fehlertext(norm[i])})")
    leer = int((norm == "").sum())
    if leer:
        meldungen.append(f"OHNE CODE {leer} Person(en)")
    zaehlung = norm[gueltig].value_counts()
    doppelt = set(zaehlung[zaehlung > 1].index)
    for c in sorted(doppelt):
        wer = ", ".join(str(faelle[i]) for i in norm.index[norm == c])
        meldungen.append(f"DOPPELT   '{c}' bei CASE {wer} -> nicht verknüpfbar, Feld bleibt leer")
    ok = gueltig & ~norm.isin(doppelt)
    return norm.where(ok, ""), meldungen


# ---------------------------------------------------------------------------
# Datenqualität: Ausschlüsse (Stufen) und Markierungen
# ---------------------------------------------------------------------------
def qualitaet(df, alle=False, rsi_grenze=RSI_STANDARD):
    """Gibt (Tabelle je Fall, Flussdiagramm als Liste (Stufe, ausgeschieden, verbleibend)) zurück."""
    def wert(name):
        return zahl(df[name]) if name in df.columns else pd.Series(np.nan, index=df.index)

    stufen = [("keine Einwilligung (EI01 ≠ 1)", wert("EI01") != 1, True)]
    stufen += [("nicht beendet (FINISHED ≠ 1)", wert("FINISHED") != 1, "FINISHED" in df.columns),
               ("nur umschauen (ZS01 = 2)", wert("ZS01") == 2, True),
               ("nicht ernsthaft (ZE01 = 2)", wert("ZE01") == 2, True),
               ("Aufmerksamkeitscheck falsch (AC01_01 ≠ 2)", wert("AC01_01") != 2, "AC01_01" in df.columns),
               (f"zu schnell (TIME_RSI > {rsi_grenze:g})", wert("TIME_RSI") > rsi_grenze, "TIME_RSI" in df.columns)]
    q = pd.DataFrame({"CASE": spalte(df, "CASE").values}, index=df.index)
    q["ausschluss"] = ""
    fluss = [("Fälle im Export", 0, len(df))]
    for i, (grund, schlecht, vorhanden) in enumerate(stufen):
        if not vorhanden:
            fluss.append((grund + " – Variable fehlt im Export, nicht geprüft", 0, int((q["ausschluss"] == "").sum())))
            continue
        if alle and i > 0:
            continue
        neu = (q["ausschluss"] == "") & schlecht
        q.loc[neu, "ausschluss"] = grund
        fluss.append((grund, int(neu.sum()), int((q["ausschluss"] == "").sum())))

    # --- Markierungen (kein Ausschluss) ---
    gleich = pd.Series(0, index=df.index)
    for items in LIKERT_SEITEN.values():
        werte = pd.DataFrame({c: wert(c) for c in items})
        werte = werte.where(werte.apply(lambda s: s.between(1, 5)))
        beantwortet = werte.notna().sum(axis=1)
        gleich += ((werte.nunique(axis=1) == 1) & (beantwortet >= 6)).astype(int)
    q["seiten_alle_gleich"] = gleich.values
    q["rsi"] = wert("TIME_RSI").values
    zeit = wert("TIME_SUM")
    q["zeit_unter_40pct_median"] = (zeit < 0.4 * zeit.median()).astype(int).where(zeit.notna()).values
    mb02, mb03 = wert("MB02_01"), wert("MB03_01")
    q["mb03_groesser_mb02"] = ((mb03 > mb02) & mb02.notna()).astype(int).values
    # AC02: Gab es in der letzten (3.) Situation eine offizielle Warnung? 1 = ja, 2 = nein
    typ3 = wert("VT01x03")
    richtig = typ3.map(lambda t: np.nan if pd.isna(t) else (1 if vignettenfaktoren(t)[0] in ("app", "sirene") else 2))
    ac02 = wert("AC02")
    q["ac02_korrekt"] = (ac02 == richtig).astype(int).where(ac02.notna() & richtig.notna()).values
    return q, fluss


# ---------------------------------------------------------------------------
# Umwandlung: Personen
# ---------------------------------------------------------------------------
def personen(df, meldungen):
    spalten = pd.read_csv(DATEN / "personen.csv", nrows=0).columns.tolist()
    aus = pd.DataFrame(index=df.index)
    mb03 = zahl(spalte(df, "MB03_01", meldungen))
    mb02 = zahl(spalte(df, "MB02_01", meldungen))
    # ohne Strom kann der Vorrat nicht länger reichen als mit Strom -> auf MB02 begrenzen
    vorrat = mb03.where(mb03.isna() | mb02.isna(), np.minimum(mb03, mb02)).fillna(mb02).clip(upper=VORRAT_KAPPE)
    bbk = vorsorge(df, vorrat, meldungen)
    extra = zusatz_spalten(df, meldungen)
    for c in spalten:
        if c == "person":
            aus[c] = ERSTE_ID + np.arange(len(df))
        elif c == "vorrat_tage":
            aus[c] = vorrat
        elif c in bbk.columns:
            aus[c] = bbk[c]
        elif c in extra.columns:
            aus[c] = extra[c]
        elif c == "mobil_eingeschraenkt":
            aus[c] = zahl(spalte(df, "MA09", meldungen)).map({1.0: 0, 2.0: 1, 3.0: 1})
        elif c in ZUORDNUNG or c in NEUE_SPALTEN:
            name, art = {**ZUORDNUNG, **NEUE_SPALTEN}[c]
            aus[c] = umkodieren(spalte(df, name, meldungen), art)
        else:
            sys.exit(f"FEHLER: Spalte '{c}' aus daten/personen.csv hat keine Zuordnung in export_sosci.py")
    for c, (name, art) in NEUE_SPALTEN.items():          # noch nicht in daten/personen.csv
        if c not in aus.columns:
            aus[c] = umkodieren(spalte(df, name, meldungen), art)
    for c in BBK_SPALTEN:                                  # BBK-Spalten, falls 01 sie noch nicht erzeugt
        if c not in aus.columns:
            aus[c] = bbk[c]
    aus = aus.copy()                                     # Frame entfragmentieren (nur Performance)
    for c in extra.columns:                              # Zusatzspalten hinten anhängen
        if c not in aus.columns:
            aus[c] = extra[c]
    # Gesundheitsangaben nur mit Einwilligung (SoSci zeigt sie sonst gar nicht, doppelt sicher)
    ohne = zahl(spalte(df, "EI02", meldungen)) != 1
    aus.loc[ohne, GESUNDHEIT] = np.nan

    faelle = spalte(df, "CASE").tolist()
    codes, code_meldungen = pruefe_codes(spalte(df, "TC01_01", meldungen), faelle)
    aus["teilnahmecode"] = codes.values
    meldungen += code_meldungen

    fehlend = aus.drop(columns=["person", "teilnahmecode"]).isna().mean()
    if (fehlend > 0).any():
        meldungen.append("Fehlende Werte (Anteil) je Spalte: "
                         + ", ".join(f"{k} {v:.0%}" for k, v in fehlend[fehlend > 0].items()))
    return aus


# ---------------------------------------------------------------------------
# Umwandlung: Vignetten (lang) – Review 2, W2
# ---------------------------------------------------------------------------
def vignetten(df, person_ids, meldungen):
    """survey_long (je Person × Slot × Zeitraum) und survey_vignetten (je Person × Slot)."""
    lang, vig = [], []
    fehlt_typ = fehlt_vh = 0
    for i in df.index:
        pid = int(person_ids[i])
        for s in (1, 2, 3):
            typ = zahl(pd.Series([df.at[i, f"VT01x0{s}"] if f"VT01x0{s}" in df.columns else ""])).iloc[0]
            if pd.isna(typ) or not 1 <= typ <= 32:
                fehlt_typ += 1
                continue
            kanal, warnung, umwelt, nachbarn = vignettenfaktoren(typ)
            basis = dict(person=pid, vignette=s - 1, slot=s, typ=int(typ), warnkanal=kanal,
                         warnung=warnung, umwelt=umwelt, nachbarn=nachbarn)
            for t in range(1, 6):
                v = zahl(pd.Series([df.at[i, f"VH{5 * (s - 1) + t:02d}"]
                                    if f"VH{5 * (s - 1) + t:02d}" in df.columns else ""])).iloc[0]
                if pd.isna(v) or not 1 <= v <= 7:
                    fehlt_vh += 1          # nicht beantwortet: Zeile fehlt (kein „zu Hause“ unterstellen)
                    continue
                code = int(v) - 1
                lang.append({**{k: basis[k] for k in ("person", "vignette", "slot", "typ")},
                             "stunde": ZEITRAUM_ENDE[t - 1], "intervall_h": ZEITRAUM_LAENGE[t - 1],
                             **{k: basis[k] for k in ("warnkanal", "warnung", "umwelt", "nachbarn")},
                             "handeln": int(code > 0), "aktion": AKTION[code]})
            rk = zahl(pd.Series([df.at[i, f"RK0{s}"] if f"RK0{s}" in df.columns else ""])).iloc[0]
            reaktion, detail = REAKTION.get(int(rk), ("", "")) if pd.notna(rk) else ("", "")
            vig.append({**basis, "reaktion": reaktion, "reaktion_detail": detail})
    if fehlt_typ:
        meldungen.append(f"Vignetten ohne gezogenen Typ (VT01x0s): {fehlt_typ} -> ausgelassen")
    if fehlt_vh:
        meldungen.append(f"Zeitraum-Antworten (VH) nicht beantwortet: {fehlt_vh} Zeilen ausgelassen")
    sp_lang = pd.read_csv(DATEN / "survey_long.csv", nrows=0).columns.tolist()
    sp_vig = pd.read_csv(DATEN / "survey_vignetten.csv", nrows=0).columns.tolist()
    return pd.DataFrame(lang, columns=sp_lang), pd.DataFrame(vig, columns=sp_vig)


def compound(df, person_ids):
    """compound (je Person × Compound-Vignette), Format laut variablen_pmt_padm.md, Abschnitt 4."""
    zeilen = []
    for i in df.index:
        for s in (1, 2):
            def w(name):
                return zahl(pd.Series([df.at[i, name] if name in df.columns else ""])).iloc[0]
            typ = w(f"VT02x0{s}")
            if pd.isna(typ) or not 1 <= typ <= 4:
                continue
            kh = w(f"KH0{s}")
            code = int(kh) - 1 if pd.notna(kh) and 1 <= kh <= 7 else None
            ks, ki, kn, ka, kt, kw = (w(f"{k}0{s}") for k in ("KS", "KI", "KN", "KA", "KT", "KW"))
            if pd.isna(ks):
                ks = w(f"KS0{s}_01")         # Skala mit einem Item heißt in SoSci KS0s_01
            if pd.isna(kt):
                kt = w(f"KT0{s}_01")
            zeilen.append({"person": int(person_ids[i]), "slot": s,
                           "netz": int(typ >= 3), "kaelte": int(typ % 2 == 0),
                           "handeln": None if code is None else int(code > 0),
                           "aktion": "" if code is None else AKTION[code],
                           "bedrohung_situativ": ks if pd.notna(ks) and 1 <= ks <= 5 else np.nan,
                           "warnweg": WARNWEG.get(int(ki), "") if pd.notna(ki) else "",
                           "notruf_ziel": kn if pd.notna(kn) and 1 <= kn <= 5 else np.nan,
                           "arzt_weg": ARZT_WEG.get(int(ka), "") if pd.notna(ka) else "",
                           "vorrat_tage_situativ": kt,
                           "waerme": kw if pd.notna(kw) and 1 <= kw <= 5 else np.nan})
    return pd.DataFrame(zeilen, columns=["person", "slot", "netz", "kaelte", "handeln", "aktion",
                                         "bedrohung_situativ", "warnweg", "notruf_ziel", "arzt_weg",
                                         "vorrat_tage_situativ", "waerme"])


def umwandeln(df, alle=False, rsi_grenze=RSI_STANDARD):
    meldungen = []
    q, fluss = qualitaet(df, alle, rsi_grenze)
    behalten = (q["ausschluss"] == "").values
    df_ok = df[behalten].reset_index(drop=True)
    pers = personen(df_ok, meldungen)
    lang, vig = vignetten(df_ok, pers["person"], meldungen)
    komp = compound(df_ok, pers["person"])
    # Person-ID auch in der Qualitätstabelle (leer bei ausgeschlossenen Fällen)
    q["person"] = pd.NA
    q.loc[behalten, "person"] = pers["person"].values
    meldungen.insert(0, f"{len(df)} Fälle im Export, {len(pers)} Personen übernommen")
    return {"personen": pers, "survey_long": lang, "survey_vignetten": vig, "compound": komp,
            "qualitaet": q}, fluss, meldungen


def _ganzzahlig(df, ausnahmen=()):
    """Ganze Zahlen ohne „.0“ schreiben; fehlend = leeres Feld (so liest pandas es wieder ein)."""
    df = df.copy()
    for c in df.columns:
        if c not in ausnahmen and df[c].dtype.kind == "f" and (df[c].dropna() % 1 == 0).all():
            df[c] = df[c].astype("Int64")
    return df


def schreiben(tabellen, fluss, meldungen, rsi_grenze):
    EXPORT.mkdir(parents=True, exist_ok=True)
    namen = {"personen": "personen_echt.csv", "survey_long": "survey_long_echt.csv",
             "survey_vignetten": "survey_vignetten_echt.csv", "compound": "compound_echt.csv",
             "qualitaet": "qualitaet_echt.csv"}
    for k, name in namen.items():
        _ganzzahlig(tabellen[k], ausnahmen=("vorrat_tage", "nachbarn", "vorrat_tage_situativ", "rsi")) \
            .to_csv(EXPORT / name, index=False)
    q = tabellen["qualitaet"]
    ok = q[q["ausschluss"] == ""]
    z = ["# Ausschlüsse und Datenqualität (echte Daten)", "",
         "*Automatisch erzeugt von `survey/export_sosci.py`. Kriterien vorab festgelegt "
         "(siehe `survey/fragebogen.md`, Abschnitt Datenqualität).*", "",
         "## Flussdiagramm", "", "| Stufe | ausgeschieden | verbleibend |", "|---|---:|---:|"]
    z += [f"| {g} | {n} | {rest} |" for g, n, rest in fluss]
    z += ["", "## Markierungen bei den verbleibenden Personen (kein Ausschluss, für Sensitivitätsanalysen)", "",
          f"- Mindestens 2 Likert-Seiten mit lauter gleichen Antworten: {int((ok['seiten_alle_gleich'] >= 2).sum())}",
          f"- Gesamtzeit unter 40 % des Medians: {int(ok['zeit_unter_40pct_median'].fillna(0).sum())}",
          f"- MB03 > MB02 (auf MB02 begrenzt): {int(ok['mb03_groesser_mb02'].sum())}",
          f"- AC02 (Manipulationscheck) falsch: {int((ok['ac02_korrekt'] == 0).sum())} "
          f"von {int(ok['ac02_korrekt'].notna().sum())} (kein Ausschluss, Post-treatment)",
          f"- RSI-Grenzwert in diesem Lauf: {rsi_grenze:g}", "", "## Meldungen", ""]
    z += [f"- {m}" for m in meldungen]
    (EXPORT / "ausschluesse.md").write_text("\n".join(z) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Selbsttest mit Kunstdaten (keine echten Personen)
# ---------------------------------------------------------------------------
def php_code(rng):
    """Python-Nachbau der PHP-Zeile aus sosci_fragen.PHP_TEILNAHMECODE. So wird geprüft,
    dass SoSci und Spiel dieselbe Prüfziffer rechnen."""
    k = rng.integers(0, 32, 5)
    s = sum((2 * i + 1) * int(kk) for i, kk in enumerate(k))
    return "".join(tc.ALPHABET[int(kk)] for kk in k) + tc.ALPHABET[s % 32]


def kunstdaten(n=10, seed=1):
    rng = np.random.default_rng(seed)
    zeilen = []
    for i in range(n):
        typen = rng.choice(np.arange(1, 33), 3, replace=False)
        z = {"CASE": str(100 + i), "FINISHED": "1", "ZS01": "1", "ZE01": "1", "EI01": "1", "EI02": "1",
             "AC01_01": "2", "AC02": "1", "TIME_RSI": "1.0", "TIME_SUM": str(rng.integers(900, 1500)),
             "MA01_01": str(rng.integers(18, 80)), "MA03": "2", "MA04": "1", "MB01": "3",
             "MB02_01": "4,5", "MB03_01": "-1" if i == 0 else "30", "MA09": str(1 + i % 3),
             "MA02_01": "2", "VO01_01": "12", "VO02": str(1 + i % 5), "VO04": "1", "NF01": str(1 + i % 6), "AS01": str(1 + i % 3),
             "SU01": "3", "SU02": "4", "SU03": str(1 + i % 5), **{f"LN01_{j:02d}": "3" for j in range(1, 7)},
             "NZ01": str(1 + i % 6), "NZ02": "1", "NZ03": "2", "VT03x01": str(1 + i % 3), "HB01": "4",
             "HB02": str(1 + i % 4), "HB03": str(1 + i % 6),
             **{f"VO03_{j:02d}": str(1 + (i + j) % 2) for j in range(1, 10)},
             "MA10": "1", "MA11": "3", "MB04": "1", "MB06": "2", "MB07": "2", "MB08": "1",
             "TC01_01": php_code(rng),
             **{f"VT01x0{s}": str(t) for s, t in zip((1, 2, 3), typen)},
             **{f"VH{j:02d}": str(rng.integers(1, 8)) for j in range(1, 16)},
             **{f"RK0{s}": str(rng.integers(1, 6)) for s in (1, 2, 3)},
             "VT02x01": "4", "VT02x02": "1", "KH01": "5", "KH02": "1", "KS01": "4", "KS02": "2",
             "KI01": "2", "KI02": "1", "KN01": "1", "KN02": "-1", "KA01": "2", "KA02": "-1",
             "KT01_01": "1,5", "KT02_01": "3", "KW01": "2", "KW02": "-1"}
        for name, art in {**ZUORDNUNG, **NEUE_SPALTEN}.values():
            z.setdefault(name, "1" if art == "janein" else str(rng.integers(1, 6)))
        zeilen.append(z)
    return zeilen


def selbsttest():
    rng = np.random.default_rng(2)
    zeilen = kunstdaten()
    zeilen[1]["EI02"] = "2"                          # keine Gesundheitseinwilligung
    zeilen[2]["TC01_01"] = zeilen[3]["TC01_01"]      # doppelter Code
    zeilen[4]["TC01_01"] = zeilen[4]["TC01_01"][:5] + ("A" if zeilen[4]["TC01_01"][5] != "A" else "B")
    zeilen[5]["EI01"] = "2"                          # keine Einwilligung -> raus
    zeilen[6]["ZE01"] = "2"                          # nicht ernsthaft -> raus
    zeilen[7]["TC01_01"] = zeilen[7]["TC01_01"].lower()   # Kleinschreibung -> wird normalisiert
    zeilen[8]["AC01_01"] = "4"                       # Aufmerksamkeitscheck falsch -> raus
    zeilen[9]["TIME_RSI"] = "2.6"                    # zu schnell -> raus
    zeilen[0]["VH03"] = "-9"                         # ein Zeitraum nicht beantwortet
    for c in LIKERT_SEITEN["PMT Bewältigung"]:       # Straightlining auf einer Seite (nur markiert)
        zeilen[3][c] = "4"
    df = pd.DataFrame(zeilen)
    tab, fluss, meldungen = umwandeln(df)
    pers, lang, vig, komp, q = (tab[k] for k in ("personen", "survey_long", "survey_vignetten", "compound", "qualitaet"))

    spalten = pd.read_csv(DATEN / "personen.csv", nrows=0).columns.tolist()
    neu = [c for c in NEUE_SPALTEN if c not in spalten]
    neu += [c for c in BBK_SPALTEN if c not in spalten]
    neu += [c for c in zusatz_spalten(df, []).columns if c not in spalten]
    assert pers.columns.tolist() == spalten + neu + ["teilnahmecode"], "Spaltenformat weicht ab"
    # BBK: 12 Liter, 2 Personen -> 3 Tage; Index = (0,3 + 0,45 + Ausstattung) / 3
    assert pers.loc[0, "wasser_tage"] == 3.0 and pers.loc[0, "bargeld_euro"] == 25
    assert pd.isna(pers.loc[4, "bargeld"])               # VO02 = 5 (keine Angabe) -> fehlend
    assert pd.isna(pers.loc[1, "medikamente_vorrat"])    # ohne EI02 kein Gesundheitsdatum
    assert pers.loc[0, "medikamente_vorrat"] == 1.5      # VO04 = 1 („weniger als 3 Tage“)
    assert pers.loc[0, "akut_reaktion"] == "anlaufstelle" and pers.loc[0, "kennt_anlaufstelle"] == 1
    # Netz-Modul: LSNS 6 × 2 = 12 -> nicht isoliert; OSSS 3 + 4 + 1 = 8; NZ01 = 1 -> 0 Kontakte
    assert pers.loc[0, "lsns_summe"] == 12 and pers.loc[0, "lsns_isoliert"] == 0
    assert pers.loc[0, "osss_summe"] == 8 and pers.loc[0, "nachbarn_kontakte"] == 0
    assert pers.loc[0, "hilfe_vorrat_tage"] == 1 and pers.loc[0, "nachsehen"] == "kenne_niemanden"
    assert pers.loc[0, "verwandte_ausserhalb"] == 1 and pers.loc[0, "nachbar_chat"] == 0
    a0 = np.mean([1 - (j % 2) for j in range(1, 10)] + [1, 1])   # Person 0: VO03_j = 1+(j%2), WK01_01/_04 = 1
    assert abs(pers.loc[0, "bbk_index"] - round((0.3 + 0.45 + a0) / 3, 3)) < 1e-9
    assert len(pers) == 6 and pers["person"].iloc[0] == ERSTE_ID
    assert pers.loc[0, "vorrat_tage"] == 4.5          # MB03 fehlt -> MB02, Dezimalkomma
    assert pers.loc[1, "vorrat_tage"] == 4.5          # MB03 = 30 > MB02 = 4,5 -> auf MB02 begrenzt
    assert pd.isna(pers.loc[1, "medikamente"])        # ohne EI02 keine Gesundheitsangaben
    assert pers.loc[0, "kinder"] == 0 and pd.isna(pers.loc[0, "erfahrung"])
    assert pers["teilnahmecode"].tolist()[2:4] == ["", ""]   # doppelt -> beide leer
    assert pers["teilnahmecode"].iloc[4] == ""        # falsche Prüfziffer
    assert tc.ist_gueltig(pers["teilnahmecode"].iloc[5]) and pers["teilnahmecode"].iloc[5].isupper()
    # Formate der Vignettendateien wie in daten/
    assert lang.columns.tolist() == pd.read_csv(DATEN / "survey_long.csv", nrows=0).columns.tolist()
    assert vig.columns.tolist() == pd.read_csv(DATEN / "survey_vignetten.csv", nrows=0).columns.tolist()
    assert len(lang) == 6 * 15 - 1 and len(vig) == 6 * 3 and len(komp) == 6 * 2
    # Faktoren und Codes nachrechnen (erste Person, Slot 1)
    t1 = int(zeilen[0]["VT01x01"])
    erste = lang[(lang.person == ERSTE_ID) & (lang.slot == 1)]
    assert (erste["typ"] == t1).all() and erste["warnkanal"].iloc[0] == WARNKANAL[(t1 - 1) // 8]
    assert erste["stunde"].tolist() == [3, 12, 48, 72]              # Zeitraum 3 fehlte
    v1 = int(zeilen[0]["VH01"]) - 1
    assert erste["handeln"].iloc[0] == int(v1 > 0) and erste["aktion"].iloc[0] == AKTION[v1]
    k1 = komp[(komp.person == ERSTE_ID) & (komp.slot == 1)].iloc[0]
    assert (k1.netz, k1.kaelte, k1.aktion, k1.warnweg, k1.arzt_weg) == (1, 1, "anlaufstelle", "radio", "persoenlich_spaeter")
    # Qualitätsstufen
    grund = dict(zip(q["CASE"], q["ausschluss"]))
    assert grund["105"].startswith("keine Einwilligung") and grund["106"].startswith("nicht ernsthaft")
    assert grund["108"].startswith("Aufmerksamkeit") and grund["109"].startswith("zu schnell")
    assert q.loc[q.CASE == "103", "seiten_alle_gleich"].iloc[0] == 1
    assert all(tc.ist_gueltig(php_code(rng)) for _ in range(10_000)), "PHP- und Python-Prüfziffer weichen ab"
    for g, n, rest in fluss:
        print(f"   {g}: {n} (bleiben {rest})")
    for m in meldungen:
        print("   " + m)
    print("Selbsttest OK: Formate (personen, survey_long, survey_vignetten, compound), Umkodierung, "
          "Ausschlussstufen, Markierungen und Codeprüfung stimmen "
          "(PHP-Formel an 10.000 Codes gegen game/teilnahmecode.py geprüft).")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rsi = next((float(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--rsi=")), RSI_STANDARD)
    if "--test" in sys.argv:
        selbsttest()
        return
    if not args:
        sys.exit(__doc__)
    tab, fluss, meldungen = umwandeln(lies_sosci(args[0]), alle="--alle" in sys.argv, rsi_grenze=rsi)
    for g, n, rest in fluss:
        print(f"   {g}: {n} (bleiben {rest})")
    for m in meldungen:
        print("   " + m)
    schreiben(tab, fluss, meldungen, rsi)
    pers = tab["personen"]
    print(f"Geschrieben: survey/export/*_echt.csv und ausschluesse.md ({len(pers)} Personen, "
          f"{(pers['teilnahmecode'] != '').sum()} mit gültigem Teilnahmecode)")


if __name__ == "__main__":
    main()
